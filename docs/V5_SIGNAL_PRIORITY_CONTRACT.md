# V5 isolated SUMO signal-priority contract — engineering increment 1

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
