# Audit the numbers offline

[Rerun](README.md) · [Timing](update.csv.xz) · [Polls](frame.csv.xz) · [Allocation census](census.csv.xz) · [Analysis](report.py)

The XZ files contain labels and numeric measurements. Run here with
Python 3.12. No compiler or downloaded library is needed.

```sh
set -eu
work=$(mktemp -d)
for table in results frames pairs
do
  python3 -B report.py "$table" . >"$work/$table.csv"
  diff -u "$table.csv" "$work/$table.csv"
done
```

## Reading the tables

- [Updates](results.csv) reports pooled nearest-rank percentiles. Durations
  in raw files are ns. `issued` and `backend` are elapsed since scheduled
  release at dispatch and backend processing start. Autonomous releases
  use backend start for both. `service` covers backend start to publication.
  `ack` stops at the checked RPC reply. Zero means no request, excluded
  from acknowledgement percentiles.
- `ready` and `picked` use the [full elapsed clock](../method.md#which-clock-answers-which-question).
  `over_period` counts ready times above 1/60 s. `blocks_over_period`
  counts paired blocks whose p95 exceeds that interval. `depth` counts occupied
  slots at handoff, including the new view. `wait` is a full-ring delay.
  Encode/decode are body-only thread CPU including decoded batch validation.
- `total_B` sums complete traffic over one measured fixture. Byte counts
  and allocation calls are also averaged per update. The census uses a
  separate replay. Subtract service and reader counts from the total
  for the request source. The duplicate JSON arm reuses JSON's census.
- [Frames](frames.csv) groups polls by scheduled phase. `pickup` times
  the UI handoff, including checks. Its percentiles use nonempty polls.
  `active` includes the synthetic work. A deadline miss includes late
  wake-up. `active_over_period` excludes it. Pickups near a boundary
  can land in an excluded warm-up poll. `pickups_outside_window` counts
  views outside the matching frame sample. Their complete pickup times
  remain in the update table. The final burst includes drain polls.
- [Pairs](pairs.csv) compares p95 ready time within each block. Positive
  gain means faster. Report the median of 100 × (1 − candidate/base) and
  the percentile interval from 20,000 resamples of 30 entire pairs with
  seed 71173. Positive regression means worse pooled reply or active
  frame p95. The duplicate JSON arm exposes scheduling noise. These
  intervals describe this VM and trace only.
