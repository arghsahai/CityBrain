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
