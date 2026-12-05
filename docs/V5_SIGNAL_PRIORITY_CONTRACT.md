# V5 isolated SUMO signal-priority contract

Updated: 2 December 2026. **ISOLATED_CONTROLLER_AND_MATCHED_DEMO_IMPLEMENTED**. The explicit matched-demo runner can intervene only in its own newly spawned synthetic SUMO process. Default CLI remains the original read-only normal-program probe. Live application mode has no controller connection or signal actuation API; its optional operator panel reads a saved local recording.

## Bounded controller and owned simulation

`PriorityController` uses injected I/O and the reviewed three-junction contract below. It checks the observed normal phase/program, minimum green (10 s), outgoing yellow (3 s), all-red (1 s), mapped incoming/outgoing lane and approach distance before a single protected movement grant. The grant lasts exactly 10 s; passage, cancellation, route change and missing observations latch reasons without unsafe immediate phase changes. Yellow/all-red precede restoration to the counterfactual normal program phase and remaining duration, extended when necessary to serve the full reviewed minimum of a newly enabled phase. Program, phase, color and next-switch read-back must match before RESTORED. A repeated request cannot reserve a junction again. Clock jumps, out-of-contract states, write/read/restore errors enter FAILED_SAFE, stop future writes and cause the owning runner to abort its disposable simulation. No safe physical fallback is claimed.

The runner validates exact generated-network hash, runtime controlled-link mapping and complete normal program; it accepts no arbitrary TraCI host or external network. Existing SignalAgent outputs remain advisory; only reviewed lane/route/next-TLS mapping in this isolated runner can become a request. Actual passage requires observed expected outgoing lane, never ETA, disappearance or teleport. Demand is one TEST ambulance plus 90 background vehicles. Generated outputs must be outside the repository, in a fresh directory. Original Chennai, research, agents and execution behavior remain unchanged.

```sh
cd /workspace/CityBrain
export PATH="/workspace/CityBrain/venv/bin:$PATH"
# Both explicit flags are required; this starts disposable local SUMO only.
venv/bin/python -m citybrain.signal_priority --matched-demo --enable-simulated-priority --output /tmp/UNUSED-v5-matched
# Optional read-only operator panel; use existing private credential setup.
venv/bin/python -m citybrain.live --mode live --database /tmp/UNUSED-v5.sqlite --signal-demo-recording /tmp/UNUSED-v5-matched/comparison.json
```

The saved comparison/telemetry contains actual TraCI transitions/read-back and trip metrics. The operator-only projection is deliberately labelled **DECLARED_LOCAL_SIMULATION_REPLAY**, provenance unverified: a local JSON file is not independently authenticated. It validates bounds/structure/consistency and strips unknown fields; it cannot prove arbitrary file authenticity. No simulator is started by live mode, and no simulation recording is exposed to citizen, crew or hospital roles. Logout clears the panel. Genuine providers stay disabled.

## Observed acceptance and limits

Current controller (including minimum restored-phase hold), seed 17 matched pair: normal ambulance travel 70 s / near-junction stopped 20 s; priority travel 51 s / stopped 2 s, two grants and both restoration read-backs verified. All 90 background vehicles completed in both arms. Background mean time loss increased 10.0101 → 19.3807 s. Seeds 1 and 42 also completed both arms/restoration, with ambulance 70→51 s and background loss respectively 10.9953→19.4066 s and 10.4856→19.0169 s. These are three seeds of the same small fixture/demand design, with background-traffic cost; they do not establish universal improvement, zero stops, Chennai benefit or field adequacy.

Regression coverage includes real SUMO route change during clearance, missing vehicle without arrival, injected read-back failure/owned-process abort, bounded grants, clock faults and restoration mismatch. The actual normal phase boundary can report nextSwitch==now; that is accepted without weakening clearance. See V5_DAILY_20261202.md for exact full/browser results and preserved historical-integrity failure. Actual active-grant cancellation now verifies the complete 10-second grant/yellow/all-red/restoration sequence; an active-grant read failure aborts without false restoration. More varied demand and unrelated browser-recovery acceptance remain useful next increments. Physical signal control remains prohibited; Chennai intervention needs its own topology/conflict/clearance/restoration review.

## Historical increment 1 — original read-only probe

The following records the earlier probe acceptance and its then-unfinished controller work. Those statements apply to that increment, not the now-explicit matched-demo runner.

**Status: CONTRACT_VALIDATED_NORMAL_READBACK; INTERVENTIONS_DISABLED.** This is a reproducible three-junction simulation fixture, a fail-closed contract validator and an actual TraCI observation probe. It is not an emergency-priority controller, a green-corridor performance result, physical signal permission or a restoration test. Original Chennai/research networks, agents and execution are unchanged.

## Reviewed fixture and checks

`simulation/priority_demo/demo.nod.xml` and `demo.edg.xml` define a straight west–east corridor through J1/J2/J3 with north/south cross streets, one lane per direction, 150 m spacing and 13.89 m/s imported demo speed. This synthetic fixture has no geographic/clinical interpretation. `netconvert` builds a separate temporary network with static programs, no turnarounds, 15 s green, 3 s yellow and 1 s all-red. Original official networks/results are never output targets.

`citybrain.signal_priority.contract` restricts this contract to exactly J1/J2/J3, program 0/static, twelve unique controlled connections per junction and the reviewed no-turnaround conflict matrix. Foe-bit direction is explicitly reversed by link index as in the generated SUMO request mask. Matrix symmetry/self-conflicts and a pinned reviewed matrix SHA-256 are checked. Altered mappings, missing conflict information, changed program types, invalid states/durations, conflicting protected greens, inadequate yellow/all-red and minimum-green violations are rejected. Ordinary SUMO permissive `g` phases retain SUMO yielding semantics; they are not converted into protected grants.

Two normal green phases each have exact outgoing yellow transitions, then all-red. Minimum normal green is 10 s (generated 15 s), yellow at least 3 s, all-red at least 1 s. These are conservative **demo contract constants**, not an assertion of field traffic-engineering adequacy. Proposed priority patterns grant a single mapped movement `G`, with all eleven other movements red; maximum proposed hold is 10 s. Proposed patterns are recorded only and never actuated.

The probe starts a new local SUMO instance on the generated network, verifies the controlled lane/via mapping and complete normal program via actual TraCI, observes all six phase indices (five distinct color strings because both all-red phases match) for 45 simulation seconds and checks each state against the validated phase program. The exact generated-network SHA-256 is rechecked before launch. The probe has no signal-setter calls and reports zero interventions. It cannot connect to a physical controller or arbitrary remote TraCI address.

## Acceptance evidence and review boundary

Eight regressions passed, including actual SUMO/TraCI read-back and negative cases for green/yellow/all-red timing, mapping, foes, unreviewed program types and network mutation after validation. A separate CLI probe observed every normal phase at all three junctions, with `source=ACTUAL_ISOLATED_SUMO_TRACI`, `state=NORMAL`, `signal_interventions=0`, `controller_implemented=false`, `restoration_tested=false` and `matched_priority_comparison_performed=false`. Code/diff review checked fixture isolation, mask interpretation, phase clearance checks, read-only TraCI usage and cleanup. This acceptance applies only to the normal-program contract/probe; it does not authorize enabling an untested priority controller.

```sh
cd /workspace/CityBrain
export PATH="/workspace/CityBrain/venv/bin:$PATH"
venv/bin/python -m pytest -q tests/test_signal_priority_contract.py
venv/bin/python -m citybrain.signal_priority --output /tmp/UNUSED-v5-priority-contract
```

Use a new output directory. `contract-probe.json` contains hashes, every controlled movement and foe mask, normal phases, proposed single-movement grants and actual read-back. No provider request, real signal control or research trial is involved.

## Required next controller increment

Before intervention enablement, add and test the bounded simulation-only state machine: NORMAL → PRIORITY_REQUESTED → CLEARANCE → SIMULATED_PRIORITY_ACTIVE → RESTORING → RESTORED, with FAILED_SAFE on uncertainty. Validate ambulance approach against its current lane, route and mapped next movement. Honor elapsed minimum green; transition all current greens to their verified yellow, hold yellow/all-red before any grant, bound grants to 10 s and prevent conflicting simultaneous requests. Route changes/cancellation/timeouts must trigger safe clearance, not an immediate incompatible phase. Detect actual junction passage without treating ETA or disappearance as passage. Verify restoration program/phase/state through TraCI before reporting RESTORED. Reconcile exceptions and disconnects without claiming safe restoration when read-back is unavailable.

The next increment also needs deterministic normal/priority matched demand/seed experiments in new temporary outputs, ambulance junction delay/travel time, interventions, background traffic effects, restoration success, and genuine controller telemetry integrated into the control center with SIMULATED provenance. No zero-stop guarantee. No current UI is allowed to imply this read-only saved probe is an active corridor controller.

The user explicitly authorized developing these isolated simulation contracts and tests in session 2; this is an internal engineering task, not indefinitely blocked by missing Chennai contracts. Physical signals remain prohibited. Chennai-specific intervention stays disabled until its own topology, conflicts, clearance and restoration contract is separately validated.


## 5 December saved diagnostic presentation

The owned runner can now record explicit `--scenario route-change` or `--scenario readback-failure`, still requiring **both** `--matched-demo --enable-simulated-priority`. Use a fresh `/tmp/UNUSED-*` output. Both diagnostics have valid_comparison=false and CLI exit1; no matched travel benefit may be inferred. Route-change injects immediately after J1's actual bounded grant and demonstrates clearance/restoration; failure injects missing read-back at t15 and aborts immediately, retaining t14 as an earlier observation and no restoration claim. Default matched flags retain the normal 70 s / priority51 s result and background loss trade-off. Default probe remains read-only.

Live projection is read-only, bounded and allowlisted: actual reasons/sample times are retained, raw errors suppressed, future/orphan/after-terminal evidence and inconsistent final/restore claims rejected. UI explicitly distinguishes saved passage, cancellation and terminal failure; older samples without times remain unknown. Actual matched and both diagnostic browser captures are linked in V5_VISUAL_REPORT_20261205.md. No physical/Chennai signal or browser actuation endpoint exists.
