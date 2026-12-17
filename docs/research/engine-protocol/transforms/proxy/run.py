"""Reproduce the forked IPC experiment. See README.md for commands."""
import csv
import io
import lzma
from pathlib import Path
import random
import subprocess
import sys

FORMATS = ("json", "cbor", "packed", "typed", "json-map", "cbor-map")
ARMS = (*FORMATS, "repeat")
COUNTS = {"sparse": (3, 21), "burst": (6, 60), "snapshot": (3, 20), "dense": (6, 60)}
BLOCKS = 30
SEED = 71173
UPDATE = ("case k bytes body issued backend encode decode ack ready picked wait depth service "
          "calls allocated producer_calls producer_bytes reader_calls reader_bytes").split()
FRAME = "case target late pickup active views calls allocated".split()


def schedule():
    rng = random.Random(SEED)
    # Evenly spaced offsets, in random order, identical within each block.
    for block, j in enumerate(rng.sample(range(BLOCKS), BLOCKS), 1):
        phase = (2*j+1)*10**9//(120*BLOCKS)
        for arm in rng.sample(ARMS, len(ARMS)):
            yield block, arm, phase


def trial(binary, arm, phase, cpus):
    mode = "json" if arm == "repeat" else arm
    run = [binary, mode, *cpus, str(phase)]
    data = subprocess.check_output(run, text=True, timeout=135)
    rows = list(csv.reader(io.StringIO(data)))
    expected = [(case, k) for case, (warm, n) in COUNTS.items()
                for k in range(warm+1, warm+n+1)]
    assert [(r[1], int(r[2])) for r in rows if r[0] == "update"] == expected
    for r in rows:
        assert r[0] in ("update", "frame")
        assert len(r) == 1 + len(UPDATE if r[0] == "update" else FRAME)
        assert all(int(x) >= 0 for x in r[2:])
    return rows


def record(binary, folder, cpus):
    assert len(cpus) == len(set(cpus)) == 4
    folder.mkdir(exist_ok=False)
    for kind, fields in [("update", UPDATE), ("frame", FRAME)]:
        (folder / (kind+".csv")).write_text(",".join(["block", "arm", "phase", *fields[:-6 if kind == "update" else -2]])+"\n")
    for block, arm, phase in schedule():
        rows = trial(binary, arm, phase, cpus)
        for kind, omit in [("update", 6), ("frame", 2)]:
            with (folder / (kind+".csv")).open("a", newline="") as f:
                writer = csv.writer(f, lineterminator="\n")
                for row in rows:
                    if row[0] == kind:
                        assert all(int(x) == 0 for x in row[-omit:])
                        writer.writerow([block, arm, phase, *row[1:-omit]])
        print(block, arm, phase, flush=True)
    for name in ("update", "frame"):
        path = folder / (name+".csv")
        path.with_suffix(".csv.xz").write_bytes(lzma.compress(path.read_bytes(), preset=6))


def census(binary, folder, cpus):
    with (folder / "census.csv").open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["arm", *UPDATE[:4], *UPDATE[-6:]])
        for mode in FORMATS:
            for row in trial(binary, mode, 8_000_000, cpus):
                if row[0] == "frame":
                    assert row[-2:] == ["0", "0"]
                else:
                    assert int(row[-6]) > 0
                    writer.writerow([mode, *row[1:5], *row[-6:]])
            print(mode, flush=True)


if __name__ == "__main__":
    task, exe, directory, *cores = sys.argv[1:]
    {"record": record, "census": census}[task](exe, Path(directory), cores)
