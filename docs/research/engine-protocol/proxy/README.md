# Reproduce the synthetic IPC run

[What it measures](../method.md) · [Results](../results.md) · [Trace](replay.cpp) · [Driver](run.py)

Run here on Linux with two allowed CPUs. This experiment used CPUs 1
(client) and 2 (service), x86-64 KVM on AMD EPYC 9V74, five vCPUs with
a four-CPU quota, Linux 6.18.64, GCC 14.2.0 and Python 3.12.14.
Use [nlohmann/json 3.12.0](https://github.com/nlohmann/json/releases/tag/v3.12.0)
for both codecs. Nothing links into Ichor.

```sh
set -eu
work=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/nlohmann/json/v3.12.0/single_include/nlohmann/json.hpp -o "$work/json.hpp"
echo "aaf127c04cb31c406e5b04a63f1ae89369fccde6d8fa7cdda1ed4f32dfc5de63  $work/json.hpp" | sha256sum -c -
g++ -std=c++20 -O3 -pthread -Wall -Wextra -Wno-mismatched-new-delete -I "$work" replay.cpp -o "$work/replay"
g++ -std=c++20 -O3 -pthread -DCHECK_BACKLOG -I "$work" replay.cpp -o "$work/backlog"
"$work/backlog"
python3 -B run.py "$work/replay" 1 2 >"$work/run.csv"
python3 -B run.py summarize "$work/run.csv"
python3 -B run.py pairs "$work/run.csv"
```

## Audit the recorded run offline

```sh
work=$(mktemp -d)
gzip -dc samples.csv.gz >"$work/saved.csv"
python3 -B run.py summarize "$work/saved.csv" | diff -u summary.csv -
python3 -B run.py pairs "$work/saved.csv" | diff -u pairs.csv -
```

[Recorded samples](samples.csv.gz) contain case labels and numeric data.
Seed 71173 randomizes case and codec order in seven blocks with a fresh
process per arm. Exclude two CPU warm-ups and three warm exchanges
(triples for sparse). Per block and unit, `wire` is one census, `cpu`
has 15 encode/decode pairs and `wall` has 20 sparse, 30 snapshot or 60
other exchanges. A zero acknowledgement means inapplicable.

[Summary](summary.csv) uses nearest ranks over pooled samples. Wire fields
give frame count, total and largest framed bytes, then encode/decode
allocation calls and requested bytes. CPU is median µs. Wall fields
give acknowledgement, reduction and active frame µs. `late` counts frames
over 1/60 s. Last columns bound the seven block p95 reductions.
[Pairs](pairs.csv) counts blocks with a lower p95 reduction time and
summarizes 100 × (candidate / base − 1) within blocks. Negative is faster.
The last two columns are the 2.5th and 97.5th percentiles of the median
over 20,000 paired block resamples, seed 71173. With seven blocks these
are exploratory. Compare codec effects within a row shape. Across shapes,
delivery or cache state may differ.
