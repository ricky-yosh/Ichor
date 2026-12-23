"""Exercise the native storage package across actual SIGKILL and reopen boundaries."""

import os
from pathlib import Path
import resource
import select
import shutil
import signal
import sqlite3
import subprocess
import tempfile
import time


STORAGE = Path(__file__).resolve().parents[1]
INITIAL = b"revision=1|event=1|result=1"
NEXT = b"revision=2|event=2|result=2|" + b"0123456789abcdef0123456789abcdef" * 131072


def build(root):
    (root / "workspace.blood").write_text(
        'Workspace { members: ["storage", "probe"], toolchain: "0.0.19" }\n'
    )
    shutil.copytree(STORAGE / "src", root / "storage/src", ignore=shutil.ignore_patterns("*_tests.blood"))
    shutil.copy(STORAGE / "package.blood", root / "storage")
    (root / "probe/src").mkdir(parents=True)
    (root / "probe/package.blood").write_text(
        'Package { name: "storeprobe", caps: [.Clock, .Env, .Fs, .Random, .Stdio], ffi: Ffi {}, deps: [Dep { name: "ichorstore", caps: [.Clock, .Fs, .Random, .Stdio] }] }\n'
    )
    shutil.copy(STORAGE / "tests/probe.blood.in", root / "probe/src/main.blood")
    subprocess.run(["blood", "pkg", "lock", "--offline"], cwd=root, check=True)
    exe = root / "storeprobe"
    subprocess.run(["blood", "build", "storeprobe.main", "--dev", "-o", exe], cwd=root, check=True)
    return exe


def check_sqlite(path, expected):
    with sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        rows = db.execute("SELECT slot,snapshot FROM ichor_session_v1").fetchall()
        assert len(rows) == 1 and rows[0][0] == 1 and rows[0][1].encode() == expected


def check_restart(exe, path, expected):
    assert subprocess.check_output([exe, path, "read"], timeout=30) == expected
    check_sqlite(path, expected)


def fail_large_write():
    resource.setrlimit(resource.RLIMIT_FSIZE, (16384, 16384))
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)


def crash_before_publish(exe, path):
    # The complete SQL transaction is visible inside the private directory
    # after journal removal. The published path must still be the old inode.
    inode = path.stat().st_ino
    deadline = time.monotonic() + 30
    with subprocess.Popen([exe, path, "update"]) as child:
        try:
            while time.monotonic() < deadline and child.poll() is None:
                for stage in path.parent.glob(f".{path.name}.blood-tmp-*/session"):
                    try:
                        if stage.stat().st_size <= len(NEXT) or Path(str(stage) + "-journal").exists():
                            continue
                    except FileNotFoundError:
                        continue
                    child.send_signal(signal.SIGSTOP)
                    _, status = os.waitpid(child.pid, os.WUNTRACED)
                    assert os.WIFSTOPPED(status), "missed the pre-rename boundary"
                    assert path.stat().st_ino == inode
                    check_sqlite(stage, NEXT)
                    child.kill()
                    assert child.wait(timeout=10) == -signal.SIGKILL
                    return
            raise AssertionError("did not observe private SQL commit before publication")
        finally:
            if child.poll() is None:
                child.kill()


def crash_after_publish(exe, path):
    with subprocess.Popen([exe, path, "hold"], stdin=subprocess.PIPE, stderr=subprocess.PIPE) as child:
        try:
            assert select.select([child.stderr], [], [], 30)[0], "missing publication witness"
            assert child.stderr.readline() == b"published\n"
            child.kill()
            assert child.wait(timeout=10) == -signal.SIGKILL
        finally:
            if child.poll() is None:
                child.kill()


def main():
    with tempfile.TemporaryDirectory(prefix="ichor-store-", dir=STORAGE / "tests") as tmp:
        root = Path(tmp)
        exe = build(root)
        path = root / "session.db"
        subprocess.run([exe, path, "create"], check=True, timeout=30)
        check_restart(exe, path, INITIAL)
        saved = path.read_bytes()
        failed = subprocess.run([exe, path, "update"], preexec_fn=fail_large_write, timeout=30)
        assert failed.returncode == 7, failed.returncode
        assert path.read_bytes() == saved
        check_restart(exe, path, INITIAL)
        assert not any(root.glob(f".{path.name}.blood-tmp-*"))
        print("write failure left the original intact", flush=True)
        crash_before_publish(exe, path)
        assert path.read_bytes() == saved
        check_restart(exe, path, INITIAL)
        print("SIGKILL after private SQL commit recovered the previous session", flush=True)
        crash_after_publish(exe, path)
        check_restart(exe, path, NEXT)
        saved = path.read_bytes()
        assert subprocess.run([exe, path, "update"], timeout=30).returncode == 3
        assert path.read_bytes() == saved
        check_restart(exe, path, NEXT)
        print("SIGKILL before reply recovered the new session and rejected a stale replay")


if __name__ == "__main__":
    main()
