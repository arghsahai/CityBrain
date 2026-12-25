# V6 matched pilot evaluation · 19 December 2026

The intervention reduced report-to-hospital time in these four synthetic conditions. The largest background penalty occurred under queued demand. The ambulance reached its destination four seconds earlier there, while summed background time loss rose by 3,770.31 vehicle-seconds. The controller returned to ordinary operation without observing the ambulance on the expected outgoing lane during the intervention. This case is **not** a confirmed priority passage.

[Comparison CSV](v6-eval-20261219/comparison.csv) · [Per-run records](v6-eval-20261219/) · [Signal contract](V6_SIGNAL_REVIEW.md)

![Time to hospital and background vehicle time loss](v6-eval-20261219/comparison.svg)

| Demand | A / B / D hospital s | C / V6 hospital s | V6 stopped s | A background loss vehicle-s | V6 background loss vehicle-s | V6 passage / restoration |
|---|---:|---:|---:|---:|---:|---|
| Normal | 157 | 122.5 | 28 | 535.72 | 470.66 | yes / yes |
| Moderate | 159.5 | 125.5 | 28 | 1,564.67 | 1,629.94 | yes / yes |
| Heavy | 165 | 130 | 28 | 5,019.46 | 7,784.15 | yes / yes |
| Queue with rejection | 197.5 | 193.5 | 58 | 12,129.57 | 15,899.88 | unconfirmed / yes |

## Reproduction

Use the repository venv with Python 3.12 and SUMO/TraCI 1.27.1. The runner is in d020eca. Launch from the repository root into a new directory.

```bash
PYTHONPATH=. python tools/evaluate_v6.py --seed 42 --output /tmp/new-v6-eval
python -m pytest -q tests/v6/test_v6_evaluation.py
```

The runner creates an independent owned SUMO and disposable database per arm, with identical demand schedules, graph, resources and scripted responses. The raw JSON records include selected fields from both actual SUMO ambulance trip records, timing samples, signal events, network hash and aggregate measures. The full temporary SUMO XML is discarded. The comparison uses 0.5 s steps, 20 s warmup and a common 240 s horizon. Operator actions occur without advancing simulation time. Some final rows can differ across software versions. Wall-clock latency is machine-dependent.

* A searches by directed distance with normal signals. B uses measured edge costs at planning time. C adds bounded signal priority to B. D adds resource-aware selection to B with normal signals. V6 combines B, reviewed priority, resource-aware selection, reservation and dynamic monitoring. Every arm uses the same dispatch and safety checks. A–C record the unconstrained first choice separately and apply a suitability veto before booking. All four A–C first choices per arm were unsuitable. No simulated patient was sent to those facilities. D and V6 start with eligible candidates only.
* The example uses a single bleeding observation with crew-confirmed bed, trauma and supplies. The queue condition rejects the first safe booking and requires an alternative. Same-transaction reassignment took zero simulation seconds. No human reaction time was modeled. Dispatch delay likewise measured zero and response time was 24.5 s in every run. Mean synchronous coordinator call latency ranged from 2.786 to 19.056 ms across runs. This excludes network, UI and simulator stepping.
* Travel duration, stopped time and distance sum SUMO trip duration, waitingTime and routeLength across the two legs. Report-to-hospital time includes insertion steps. Background loss sums SUMO timeLoss for departed vehicles including unfinished trips. Scheduled vehicles unable to enter are excluded. The queued condition had 354 departures in A and 327 in V6. These totals do not capture the full cost of delayed insertion.
* No simultaneous conflicting protected greens were sampled at the reviewed junction. All eight interventions restored the normal program, six observed passage. The control case counts protected-green conflicts only. Permissive turns, pedestrian safety and field conflicts require separate validation. The booking audit checks leftover holds and negative availability at completion. Single-incident runs did not exercise concurrent contention. See the separate M3 competition tests and M4 disappearance, cancellation and loss-of-read-back regressions.
* One seed and one mapped corridor per condition cannot establish statistical superiority. A/B/D produced equal travel times, as did C/V6. All 20 had zero dynamic switches. The separate TEST closure regression demonstrates a real reroute on a different path. The matched results isolate a signal effect here and cannot attribute a benefit to every integrated component. No clinical outcome, scientific novelty, field safety or citywide generalization follows.

## M5-QUEUE-002 · Queue and rejection follow-up, 20 December

**All three queued ambulances reached the expected exit lane after ordinary signals had resumed.** The controller logs correctly counted zero confirmed passages during intervention. A read-only measurement now follows the same vehicle and route beyond restoration. It records the first observation on the exact expected outgoing lane, without inferring when the vehicle crossed the stop line. The observation stops on cancellation, route change or loss of tracking. No signal commands, controller timing or runtime files changed for this follow-up.

[Six paired records](v6-queue-20261220/paired.csv) · [Raw JSON including junction samples](v6-queue-20261220/)

| Seed | A → V6 hospital time (s) | Extra background loss (vehicle-s) | A → V6 departures | V6 distance to stop line at end of green (m) | First V6 exit observation (s) |
|---|---:|---:|---:|---:|---:|
| [42](v6-queue-20261220/queue-42-V6.json) | 197.5 → 193.5 | 3,770.31 | 354 → 327 | 16.00 | 156.5 |
| [43](v6-queue-20261220/queue-43-V6.json) | 196 → 194 | 3,838.35 | 355 → 326 | 12.95 | 154 |
| [44](v6-queue-20261220/queue-44-V6.json) | 191.5 → 191 | 4,381.10 | 355 → 326 | 17.77 | 156.5 |

Hospital time is relative to report. Junction times use the common simulator clock. At 107 s five vehicles were ahead on the incoming lane in each V6 run. At 117 s the prescribed ten-second grant ended. At 124 s the normal program was verified. The ambulance was still upstream in all three cases. Each run had zero sampled protected-green conflicts, booking conflicts and reroutes. The six results matched the corresponding runs without the trace on network hash, signal history, ambulance trips and every metric except wall-clock decision latency. Seed 42 is a reproduction of an earlier pair. Seeds 43 and 44 are additional conditions.

The observed gains of 0.5–4 s accompanied substantial background delay despite fewer departures. The totals exclude traffic that never entered. This sample covers one approach, one scripted rejection and one receiving facility. It cannot establish a general priority benefit. Before considering a timing change, evaluate whether an approach queue can discharge within the existing grant across different routes. Keep clearance and restoration constraints intact.

From the repository root, run the existing evaluation with a new output directory for each seed or reproduce just the paired subset with the following command. The CSV above contains the metrics fields in the same iteration order.

```bash
PYTHONPATH=. python - <<'PY'
from tools.evaluate_v6 import run, NET, sha256, json, Path
directory = Path('v6-queue-check')
directory.mkdir(exist_ok=False)
for seed in (42, 43, 44):
    for arm in ('A', 'V6'):
        record = run(arm, 'queue', seed)
        record['network_sha256'] = sha256(NET.read_bytes()).hexdigest()
        (directory / f'queue-{seed}-{arm}.json').write_text(json.dumps(record, indent=2) + '\n')
PY
```

## M4-QUEUE-001 / M5-QUEUE-002 · 21 December 2026

**Retain the published controller.** In five queue-with-rejection pairs the candidate prevented three ineffective interventions but delayed the ambulance by 2, 2 and 3 seconds in those cases. It left two ineffective grants in place. Across the five pairs the mean increase in report-to-hospital time was 1.4 s (range 0–3). Mean background loss fell by 2,299.34 vehicle-seconds (range 0–4,052.01). More vehicles entered in the three changed runs. Uninserted vehicles are excluded from the sum. No new successful priority passage or ambulance time benefit was observed.

[All paired differences, losses and departures](v6-eligibility-20261221/paired.csv) · [TraCI samples, matched staging, actual paths, decision inputs and signal histories](v6-eligibility-20261221/)

Before comparison, all six published A/V6 rows for seeds 42–44 reproduced on 43e94c3 including signal events, measured trips and junction traces. Only wall-clock decision times were excluded. The following study compares two **integrated V6** arms. Both use the same demand, random seed, 20 s warmup, scripted actions, graph, 240 s horizon, fleet and resource profiles within each pair. The harness checks equality of initial staging and measured paths. The first three existing-policy rows also matched the published V6 metrics excluding wall time.

| Layout and demand | Seed | Existing → candidate | Hospital time (s) | Background loss (vehicle-s) |
|---|---:|---|---:|---:|
| Pilot queue | 42 | Ineffective → ineffective | 193.5 → 193.5 | 15,899.88 → 15,899.88 |
| Pilot queue | 43 | Ineffective → declined | 194 → 196 | 15,842.57 → 12,004.22 |
| Pilot queue | 44 | Ineffective → ineffective | 191 → 191 | 15,898.15 → 15,898.15 |
| Pilot queue | 45 | Ineffective → declined | 209 → 211 | 15,790.66 → 12,184.34 |
| Pilot queue | 46 | Ineffective → declined | 190 → 193 | 15,809.73 → 11,757.72 |
| Pilot normal | 45 | Successful in both | 133 → 133 | 451.90 → 451.90 |
| Pilot heavy | 46 | Exit during return yellow in both | 129 → 129 | 7,903.88 → 7,903.88 |
| Cross moderate | 45 | Aborted in both | 92.5 → 92.5 | 1,538.40 → 1,538.40 |
| Cross heavy | 46 | Aborted in both | 86 → 86 | 5,295.10 → 5,295.10 |
| Diversion normal | 45 | No request in either | 115 → 115 | 436.59 → 436.59 |
| Diversion moderate | 46 | No request in either | 106.5 → 106.5 | 1,549.89 → 1,549.89 |

The research filter only withholds a request before clearance. It defers blocked receiving lanes and arrivals predicted more than 16 s away. For each exact signal link it measures entry spacing on the internal lane between successive previously halted vehicles under continuous ordinary protected green. Estimated service time is the larger of the median observed headway and the existing 2 s proxy, using 2 s without samples. If the vehicles already ahead on the incoming lane plus the ambulance cannot fit in ten seconds, it declines that route and link for the approach. Otherwise the existing controller decides. It cannot lengthen a grant or override any safety check. This estimate misses vehicles still upstream and additional arrivals during clearance. For seeds 42 and 44 it saw four ahead when deciding and five at grant start.

A successful grant requires actual outgoing-lane observation during the protected window. An explicit cancellation is an abort. A grant without either is ineffective under this definition, including an exit at 118 s after return yellow began at 117 s. The raw passage counter retains that observation. Across 22 runs, 15 grants restored, two succeeded within green, four aborted and nine were ineffective. No blocked exit at grant, sampled conflicting protected greens, reported collisions or clearance timing violations were observed. The two cross pairs approached link 4 instead of link 0 at the same reviewed junction. Both diversion pairs used the original pilot staging with the third edge closed after the first verified pose. Each arm applied one verified diversion and completed both legs without crossing the priority junction.

Run `PYTHONPATH=. python tools/study_v6_queue.py --output NEW_DIRECTORY` and `python -m pytest -q tests/v6/test_v6_queue_study.py tests/v6/test_v6_evaluation.py`. The paired sample does not establish significance, field safety, citywide coverage or clinical benefit. Further work needs independent demand and an explicit trade-off between emergency travel time and background delay.

### Runtime replication

[Six original queue records](v6-review-20261221/reproduced.txt) were checked at 43e94c3 before the candidate study. Running the same eleven pairs again at 2df58f3e6b8f4e82d516f5aaedf022fa54a8c89b produced an identical paired CSV. [All 22 arms matched](v6-review-20261221/replication.json) including legal route sequences, measured headways, grant checks, network hash, outcomes and signal history. Only wall-clock decision_ms samples and their decision_mean_ms and decision_max_ms summaries were excluded from the JSON comparison. This repeated execution checks reproducibility after the transaction fixes. It adds no independent seeds to the sample.

## M5-QUEUE-003 · Waiting before entry, 23 December 2026

[Paired results](v6-entry-20261223/paired.csv) · [Raw per-arm traces](v6-entry-20261223/) · [Reproduction code](../tools/study_v6_entry.py)

The earlier cost measure sums SUMO tripinfo timeLoss for background vehicles that entered the network. The arms admitted different numbers. To measure unmet demand we now also integrate the queue **outside** the network. Both measures stop at 240 s. Waiting after that horizon is unknown.

The same fixed-period flow definitions schedule 374 vehicles per run in [0, 240) s. Every half second the read-only observer collects newly departed IDs and counts TraCI pending background IDs. At the horizon, the departed and pending sets must be disjoint and together equal the scheduled IDs. The area under the pending count must exactly equal the sum of two quantities.

1. For vehicles that entered, elapsed time between scheduled and actual insertion. SUMO reports these departures on the step ending 0.5 s after its start.
2. For vehicles still pending, elapsed time from scheduled departure to the horizon.

Tripinfo must independently agree on the number admitted. The original background time loss and this additional pre-entry wait are reported separately. Vehicles that entered but did not complete still contribute measured loss. No penalty is assigned for events after the horizon.

This uses the same queue, first-facility rejection, staging, pilot routes, clocks and eligibility filter as the 21 December comparison. All ten arms for seeds 42–46 matched the saved traces, excluding only the new entry fields and three wall-clock latency fields. Seeds 47–51 are additional replications of that same synthetic process. All differences below are **candidate minus existing**. Time to hospital is measured from the report. Both cost columns are vehicle-seconds. Pending is the change in vehicles still outside at 240 s.

| Seed | Existing → candidate | Δ hospital (s) | Δ in-network loss | Δ pre-entry wait | Δ pending |
|---:|---|---:|---:|---:|---:|
| 42 | ineffective → ineffective | 0.0 | 0.0 | 0.0 | 0 |
| 43 | ineffective → no request | 2.0 | -3838.35 | -2698.5 | -29 |
| 44 | ineffective → ineffective | 0.0 | 0.0 | 0.0 | 0 |
| 45 | ineffective → no request | 2.0 | -3606.32 | -2737.0 | -32 |
| 46 | ineffective → no request | 3.0 | -4052.01 | -2612.5 | -29 |
| 47 | ineffective → no request | 2.0 | -3613.9 | -2781.0 | -30 |
| 48 | ineffective → no request | 0.5 | -3752.22 | -2610.5 | -29 |
| 49 | ineffective → no request | 1.5 | -3979.96 | -2693.5 | -30 |
| 50 | ineffective → ineffective | 0.0 | 0.0 | 0.0 | 0 |
| 51 | ineffective → no request | 1.5 | -3576.28 | -2508.5 | -26 |
| 42–46 | Mean | 1.40 | -2299.34 | -1609.60 | -18.00 |
| 47–51 | Mean | 1.10 | -2984.47 | -2118.70 | -23.00 |

**Retain the runtime controller.** The candidate withheld seven ineffective interventions but left three ineffective grants. Neither arm produced a protected-window passage in this queue sample. All 13 granted interventions restored. No sampled conflicting protected greens, reported collisions or blocked exits at grant were observed. In the seven changed pairs, 38–44 more background vehicles completed their trips by 240 s. Hospital arrival took 0.5–3 s longer. Lower entry delay reinforces the measured trade-off. It does not establish how to weight those outcomes. Changing seeds cannot validate independent demand, a benefit outside this scenario or safe operation in the field.

Run with the restored environment and an unused output directory. The runner performs 20 fresh owned simulations and creates paired.csv plus ten JSON files. To check replication, compare each arm for seeds 42–46 against the corresponding v6-eligibility-20261221/pilot-queue-SEED.json after excluding entry, decision_ms, metrics.decision_mean_ms and metrics.decision_max_ms. Leave the published records unchanged.

```bash
PYTHONPATH=. python tools/study_v6_entry.py --output NEW_DIRECTORY
python -m pytest -q tests/v6/test_v6_entry.py
```

## M5-CLEAR-001 · Integrated replay after the clearance fix, 25 December

The [new controller predicate](V6_SIGNAL_REVIEW.md) delayed two transitions in a dedicated slow-vehicle challenge. It did not change measured ambulance trips, background loss or signal events in the six integrated V6 scenarios below. [Raw results](v6-clearance-20261225/replay/) are fresh owned SUMO runs on runtime 792b94b. The [comparison test](../tests/v6/test_v6_clearance_replay.py) compares saved outputs with the V6 arms of 19 and 20 December, including all previously recorded queue traces. It excludes wall-clock decision latencies. This was a regression check. No new demand source, baseline arm or performance claim is implied.

| Demand | Seed | First observed exit (simulation s) | Phase at exit | Report to hospital (s) | Background loss (vehicle-s) |
|---|---:|---:|---|---:|---:|
| Normal | 42 | 110.5 | Protected | 122.5 | 470.66 |
| Moderate | 42 | 113.5 | Protected | 125.5 | 1,629.94 |
| Heavy | 42 | 118 | Return yellow | 130 | 7,784.15 |
| Queue | 42 | 156.5 | Ordinary | 193.5 | 15,899.88 |
| Queue | 43 | 154 | Ordinary | 194 | 15,842.57 |
| Queue | 44 | 156.5 | Ordinary | 191 | 15,898.15 |

All six grants ran from 107 to 117 s and restored at 124 s. Two exits occurred under protected green. One was measured during yellow. All three queue exits followed restoration. Under the existing evaluation definition four grants were ineffective.

To repeat into a fresh directory from the repository root with the restored environment, run the following. The pytest command checks the committed evidence independently of the new directory.

```bash
python - <<'PY'
import json
from pathlib import Path
from tools.evaluate_v6 import run
out = Path('NEW_REPLAY_DIRECTORY')
out.mkdir()
for demand in ('normal', 'moderate', 'heavy', 'queue'):
    for seed in ((42, 43, 44) if demand == 'queue' else (42,)):
        result = run('V6', demand, seed)
        (out/f'{demand}-{seed}.json').write_text(json.dumps(result, indent=2) + '\n')
PY
python -m pytest -q tests/v6/test_v6_clearance_replay.py
```
