"""Private, local, opt-in files for the built-in disposable fixtures."""

import os
from contextlib import contextmanager
import re
import stat

from agent_report import digest, encode, FIELDS, uint


def message(method, payload, stdout, doc, expected):
    # Never capture argv, environment, transport frames, setup observations or stderr.
    if method not in FIELDS or set(doc) - {"jsonrpc", "id", "cli_version", "operation", "status",
                                            "result", "error", "next_action"}:
        raise ValueError("unrecognized fixture envelope")
    if expected:
        err = doc["error"]
        details = err["data"]["details"]
        allowed = {"target", "expected", "current", "changed_paths", "current_revision", "current_observation"}
        if (method, expected) == ("debug.step", "conflict.stale_observation"):
            allowed.update(("expected_revision", "expected_observation"))
            if "expected_revision" in details and not uint(details["expected_revision"]):
                raise ValueError("invalid expected revision")
            if "expected_observation" in details:
                pin = details["expected_observation"]
                if not isinstance(pin, dict) or set(pin) != {"tick", "sequence"} or not all(map(uint, pin.values())):
                    raise ValueError("invalid expected observation")
        if (err["message"] != expected or set(err) != {"code", "message", "data"}
                or set(err["data"]) != {"code", "details"} or err["data"]["code"] != expected
                or set(details) - allowed):
            raise ValueError("unexpected diagnostics")
    elif "error" in doc or (method != "control.discover" and re.search(rb'"diagnostics?"\s*:', stdout)):
        raise ValueError("unexpected failure")
    # The full schema can legitimately describe point.grant. A grant file is never a payload.
    if re.search(rb'(?:[/\\][^"/\\]*|\b(?:owner|debug|viewer|agent|a|b))\.grant\b|'
                 rb'"(password|authorization|secret|api_key|access_token|credential|stderr)"\s*:', payload + encode(doc), re.I):
        raise ValueError("unsafe fixture data")
    return encode(dict(method=method, stdin=payload.decode(), stdout=stdout.decode())) + b"\n"


@contextmanager
def directory(name, parent=None, create=False):
    if create:
        os.mkdir(name, mode=0o700, dir_fd=parent)
    fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        info = os.fstat(fd)
        if create and (info.st_uid != os.geteuid() or info.st_mode & 0o077):
            raise ValueError("expected private directory")
        yield fd
    finally:
        os.close(fd)


def write(folder, name, data):
    fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600, dir_fd=folder)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)


def read(folder, name):
    if os.path.basename(name) != name:
        raise ValueError("invalid evidence name")
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("expected regular file")
        data = stream.read(64 * 1024 * 1024 + 1)
        if not data or len(data) > 64 * 1024 * 1024:
            raise ValueError("missing or oversized evidence")
        return data


def gaps(folder, report):
    """Resolve fixed filenames only. Never follow a reference supplied by a report."""
    if not report["raw_requested"]:
        return ["raw conversations"]
    try:
        if digest(read(folder, "registration.json")) != report["registration"]:
            return ["registration"]
        for n, run in enumerate(report["runs"], 1):
            with directory(str(n), folder) as sub:
                for name in ["conversation.jsonl", *report["fixture"]["artifacts"]]:
                    key = f"{n}/{name}"
                    actual = digest(read(sub, name))
                    if actual != run["files"].get(key) or (name != "conversation.jsonl" and
                                                           actual != run["artifacts"].get(name)):
                        return ["missing or altered " + key]
    except (OSError, KeyError, ValueError):
        return ["missing or unreadable evidence"]
    return []
