"""Run the offline IPC proxy or summarize a captured CSV. See ../method.md."""
import csv
import math
import random
import statistics
import subprocess
import sys
from collections import defaultdict

CASES = ["sparse", "parts", "batch", "delta", "latest", "folded", "resume", "snapshot"]
FORMATS = ["json", "cbor", "split"]


def record(binary, client, server):
    rng = random.Random(71173)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["block", "codec", "metric", "case", "values"])
    for block in range(1, 8):
        # A fresh process per arm. Keep the paired runs close in time.
        for case in rng.sample([*CASES, "idle"], len(CASES) + 1):
            formats = ["json"] if case == "idle" else rng.sample(FORMATS, 3)
            for fmt in formats:
                rounds = {"sparse": 20, "snapshot": 30}.get(case, 60)
                cmd = [binary, case, fmt, str(rounds), "15", client, server]
                data = subprocess.check_output(cmd, text=True)
                for metric, unit, values in (s.split(",", 2) for s in data.splitlines()):
                    writer.writerow([block, fmt, metric, unit, values])
                sys.stdout.flush()
                print(block, case, fmt, file=sys.stderr, flush=True)


def percentile(samples, p):
    return sorted(samples)[math.ceil(len(samples) * p / 100) - 1]


def summarize(path, paired=False):
    records = defaultdict(lambda: defaultdict(list))
    with open(path, newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["case"], row["codec"]
            records[key][row["metric"]].append((int(row["block"]), row["values"]))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not paired:
        writer.writerow("case codec frames bytes max_frame enc_new enc_B dec_new dec_B "
                        "enc_us dec_us n ack50_us ack95_us apply50_us apply95_us frame50_us "
                        "frame95_us frame_max_us late block95_min_us block95_max_us".split())
    cases = ["idle", "apply", "undo", "redo", *CASES[1:]]
    tails = {}
    for case in cases:
        for fmt in (["json"] if case == "idle" else FORMATS):
            data = records[case, fmt]
            wire = {values for _, values in data["wire"]}
            assert len(wire) == 1
            n = 20 if case in cases[1:4] else 30 if case == "snapshot" else 60
            for metric, expected in [("wire", 1), ("cpu", 15), ("wall", n)]:
                assert sorted(b for b, _ in data[metric]) == sorted(list(range(1, 8)) * expected)
            cpu = [list(map(float, s.split(","))) for _, s in data["cpu"]]
            wall = [(b, *map(float, s.split(","))) for b, s in data["wall"]]
            enc, dec = (percentile(col, 50) for col in zip(*cpu))
            _, ack, apply, frame = zip(*wall)
            p95s = [percentile([t for b, _, t, _ in wall if b == block], 95)
                    for block in range(1, 8)]
            tails[case, fmt] = p95s
            if paired:
                continue
            writer.writerow([case, fmt, *wire.pop().split(","), enc, dec, len(wall),
                             *[percentile(col, p) if any(col) else ""
                               for col in (ack, apply, frame) for p in (50, 95)],
                             max(frame), sum(f > 1e6 / 60 for f in frame), min(p95s), max(p95s)])
    if paired:
        writer.writerow("base candidate lower_p95_blocks median_pct min_pct max_pct "
                        "bootstrap_low_pct bootstrap_high_pct".split())

        def compare(base, other):
            changes = [100 * (b / a - 1) for a, b in zip(tails[base], tails[other])]
            rng = random.Random(71173)
            # Resample the paired blocks, never individual correlated frame times.
            draws = [statistics.median(rng.choices(changes, k=len(changes)))
                     for _ in range(20000)]
            writer.writerow(["/".join(base), "/".join(other), sum(c < 0 for c in changes),
                             *[round(f(changes), 1) for f in (statistics.median, min, max)],
                             *[round(percentile(draws, p), 1) for p in (2.5, 97.5)]])

        for case in cases[1:]:
            for fmt in FORMATS[1:]:
                compare((case, "json"), (case, fmt))
        for a, b in [("parts", "batch"), ("batch", "delta"), ("batch", "latest"),
                     ("latest", "folded"), ("delta", "folded"), ("snapshot", "resume")]:
            compare((a, "json"), (b, "json"))


if __name__ == "__main__":
    if sys.argv[1] in ("summarize", "pairs"):
        summarize(sys.argv[2], sys.argv[1] == "pairs")
    else:
        record(*sys.argv[1:])
