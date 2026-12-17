# Rerun the process comparison

[Method](../method.md) · [Script](trace.hpp) · [Layouts](layout.hpp) · [Processes](trial.cpp) · [Checks](check.cpp)

Use Linux x86-64 and four distinct allowed CPU IDs for service, worker,
UI and request source. The recorded VM used CPUs 1–4 on AMD EPYC 9V74,
KVM, five vCPUs with four CPUs of quota, Linux 6.18.64, GCC 14.2.0
and Python 3.12.14. Run here. Download only the pinned
[JSON header](https://github.com/nlohmann/json/releases/tag/v3.12.0)
into temporary storage. No dependency is installed in Ichor.

```sh
set -eu
work=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/nlohmann/json/v3.12.0/single_include/nlohmann/json.hpp -o "$work/json.hpp"
echo "aaf127c04cb31c406e5b04a63f1ae89369fccde6d8fa7cdda1ed4f32dfc5de63  $work/json.hpp" | sha256sum -c -
build_proxy() {
  g++ -std=c++20 -O3 -pthread -Wall -Wextra -Wno-mismatched-new-delete -I "$work" "$@"
}
build_proxy check.cpp -o "$work/check"
build_proxy trial.cpp -o "$work/trial"
build_proxy -DCENSUS trial.cpp -o "$work/census"
build_proxy -DSTALL_CHECK trial.cpp -o "$work/stall"
"$work/check"
"$work/stall" packed 1 2 3 4 8000000 | awk -F, '$1=="frame" && $2=="sparse" && $5>=22000000'
python3 -B run.py record "$work/trial" "$work/runs" 1 2 3 4
python3 -B run.py census "$work/census" "$work/runs" 1 2 3 4
python3 -B report.py results "$work/runs"
python3 -B report.py frames "$work/runs"
python3 -B report.py pairs "$work/runs"
```

## Repeatability

[Driver](run.py) seed 71173 shuffles seven arms in 30 blocks with a new
process pair per arm. Each block uses one of 30 evenly spaced UI phase
offsets. Repeat compact JSON under a second label as a noise check.
Discard 3 sparse, 6 burst, 3 snapshot and 6 dense warm-ups. The first
0.5 s supplies idle polls. Run the artificial 22 ms UI delay separately.
Each arm runs sparse, burst, reconnect and dense in that order. Warm-up
backlog carries into the measured window. A blocked writer cannot reset
the next scheduled release time.

A separate build counts ordinary C++ `new` and `new[]` calls and requested
bytes during each exchange. Include the request source, service and
receiver. Polling must allocate nothing. Exclude initial models, the
preallocated 10 MiB view ring, direct C and aligned allocations, socket
buffers and telemetry. No peak or resident memory claim.
The saved census is XZ-compressed after collection. The reader also
accepts the uncompressed CSV produced by the driver.

[Audit the saved samples and column definitions](samples.md)
