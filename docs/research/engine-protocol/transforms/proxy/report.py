"""Verify paired samples and print one CSV. No external Python dependencies."""
import bisect
import csv
import itertools
import lzma
import math
from pathlib import Path
import random
from statistics import mean, median
import sys
from collections import defaultdict

from run import ARMS, BLOCKS, COUNTS, FORMATS, SEED, schedule

PERIOD = 1e9 / 60


def read(folder, name):
    path = folder / (name+".csv.xz")
    with (lzma.open(path, "rt", newline="") if path.exists()
          else path.with_suffix("").open(newline="")) as stream:
        for row in csv.DictReader(stream):
            yield {k: (v if k in ("case", "arm") else int(v)) for k, v in row.items()}


def collect(folder):
    groups = defaultdict(list)
    controls = {}
    plans = list(schedule())
    phases = {(b, a): p for b, a, p in plans}
    for kind in ("update", "frame", "census"):
        order = []
        for r in read(folder, kind):
            case, arm = r["case"], r["arm"]
            if kind != "census":
                assert r["phase"] == phases[r["block"], arm]
                key = r["block"], arm, r["phase"]
                if not order or order[-1] != key:
                    order.append(key)
            groups[kind, case, arm].append(r)
            if kind == "frame":
                assert r["pickup"] <= r["active"] and r["views"] <= 8
                continue
            # Only the transform body may change size.
            overhead = r["bytes"] - r["body"]
            assert overhead == controls.setdefault((case, r["k"]), overhead) > 0
            if kind == "update":
                assert (r["issued"] <= r["backend"] <= r["ready"] <= r["picked"]
                        and r["ready"] == r["backend"] + r["service"])
                assert 1 <= r["depth"] <= 8
                assert not r["ack"] or r["backend"] <= r["ack"] <= r["ready"]
        if kind != "census":
            assert order == plans

    for arm in ARMS:
        fmt = arm if arm in FORMATS else "json"
        for case, (warm, n) in COUNTS.items():
            updates = groups["update", case, arm]
            census = groups["census", case, fmt]
            assert [r["k"] for r in census] == list(range(warm+1, warm+n+1))
            for field in ["k", "bytes", "body"]:
                assert [r[field] for r in updates] == [r[field] for r in census]*BLOCKS
            assert [r["block"] for r in updates] == [i for i in range(1, BLOCKS+1) for _ in range(n)]
        for case in ("idle", *COUNTS):
            frames = groups["frame", case, arm]
            assert {r["block"] for r in frames} == set(range(1, BLOCKS+1))
    return groups


def pct(values, p):
    data = sorted(values)
    return data[math.ceil(len(data)*p/100)-1]


def series(rows, k):
    return [r[k] for r in rows]


def results(g):
    for case in COUNTS:
        for arm in ARMS:
            rows = g["update", case, arm]
            alloc = g["census", case, arm if arm in FORMATS else "json"]
            stats = dict(case=case, arm=arm, n=len(rows),
                         total_B=sum(series(rows, "bytes"))//BLOCKS,
                         mean_B=mean(series(rows, "bytes")),
                         mean_body_B=mean(series(rows, "body")))
            for key in ["calls", "allocated", "producer_calls", "producer_bytes",
                        "reader_calls", "reader_bytes"]:
                stats["mean_"+key] = mean(series(alloc, key))
            for key in ["encode", "decode"]:
                stats[key+"50_us"] = pct(series(rows, key), 50)/1e3
            for key in ["ready", "picked", "backend", "service", "ack"]:
                samples = [t for t in series(rows, key) if t or key != "ack"]
                for p in (50, 95):
                    stats[f"{key}{p}_ms"] = pct(samples, p)/1e6
            stats.update(ready_max_ms=max(series(rows, "ready"))/1e6,
                         over_period=sum(r["ready"] > PERIOD for r in rows),
                         blocks_over_period=sum(t > PERIOD for t in tails(rows, "ready")),
                         ack_n=sum(bool(r["ack"]) for r in rows),
                         waits=sum(bool(r["wait"]) for r in rows),
                         max_depth=max(series(rows, "depth")))
            yield stats


def frames(g):
    # Reconcile every source timestamp with the UI sampling windows in trace.hpp.
    epochs = {"sparse": (500_000_000, 10), "burst": (2_900_000_000, 60),
              "snapshot": (4_000_000_000, 8), "dense": (6_875_000_000, 60)}
    for case in ("idle", *COUNTS):
        for arm in ARMS:
            rows = g["frame", case, arm]
            busy = [r["pickup"] for r in rows if r["views"]]
            active = series(rows, "active")
            windows = defaultdict(list)
            for r in rows:
                start = r["target"]+r["late"]
                windows[r["block"]].append((start, start+r["pickup"]))
            outside = 0
            for u in g["update", case, arm]:
                start, hz = epochs[case]
                t = start+u["phase"]+(u["k"]-1)*10**9//hz+u["picked"]
                spans = windows[u["block"]]
                j = bisect.bisect_right(spans, (t, math.inf))-1
                outside += j < 0 or t > spans[j][1]
            yield dict(case=case, arm=arm, polls=len(rows), busy=len(busy),
                       pickups_outside_window=outside,
                       pickup95_us=pct(busy, 95)/1e3 if busy else "",
                       max_pickup_us=max(busy)/1e3 if busy else "",
                       pickup_over_1ms=sum(x > 1e6 for x in busy),
                       pickup_over_period=sum(x > PERIOD for x in busy),
                       multi_view_polls=sum(r["views"] > 1 for r in rows),
                       late95_ms=pct(series(rows, "late"), 95)/1e6,
                       active50_ms=pct(active, 50)/1e6, active95_ms=pct(active, 95)/1e6,
                       active99_ms=pct(active, 99)/1e6, active_max_ms=max(active)/1e6,
                       active_over_period=sum(t > PERIOD for t in active),
                       deadline_misses=sum(r["late"]+r["active"] > PERIOD for r in rows))


def tails(rows, key):
    return [pct([r[key] for r in group if r[key] or key != "ack"], 95)
            for _, group in itertools.groupby(rows, lambda r: r["block"])]


def pairs(g):
    comparisons = [("json", x) for x in ("repeat", "cbor", "packed", "typed")]
    comparisons += [("json-map", "json"), ("cbor-map", "cbor"),
                    ("cbor", "typed"), ("typed", "packed")]
    rng = random.Random(SEED)
    resamples = [rng.choices(range(BLOCKS), k=BLOCKS) for _ in range(20_000)]
    for case in COUNTS:
        for base, other in comparisons:
            x, y = (g["update", case, a] for a in (base, other))
            a, b = tails(x, "ready"), tails(y, "ready")
            changes = [100*(1-v/u) for u, v in zip(a, b, strict=True)]
            intervals = [median(changes[i] for i in draw) for draw in resamples]
            out = dict(case=case, base=base, candidate=other,
                       byte_saving_pct=100*(1-sum(series(y, "bytes"))/sum(series(x, "bytes"))),
                       lower_p95_blocks=sum(t > 0 for t in changes),
                       median_gain_pct=median(changes), low_pct=pct(intervals, 2.5),
                       high_pct=pct(intervals, 97.5))
            for k in ("ack", "active"):
                kind = "frame" if k == "active" else "update"
                pooled = [pct([t for t in series(g[kind, case, fmt], k) if t], 95)
                          for fmt in (base, other)]
                out[k+"_regression_pct"] = 100*(pooled[1]/pooled[0]-1)
            yield out


if __name__ == "__main__":
    assert __debug__, "keep assertions enabled"
    table, folder = sys.argv[1:]
    groups = collect(Path(folder))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    for index, row in enumerate({"results": results, "frames": frames, "pairs": pairs}[table](groups)):
        if not index:
            writer.writerow(row.keys())
        writer.writerow([round(x, 4) if isinstance(x, float) else x for x in row.values()])
