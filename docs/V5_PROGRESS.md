# CityBrain V5 development checkpoint

Updated: 4 December 2026 (Asia/Kolkata). Read [V5_ROADMAP.md](V5_ROADMAP.md) and [../AGENTS.md](../AGENTS.md). Overall status: **IN_PROGRESS**.

## Current implementation

Four dedicated TEST workspaces share persistent scoped missions, manual/consented browser positions, explicit route approvals/arrivals, structured assessment, per-mission facility acceptance, both legs and completion/cancellation. Existing traffic replay/diversion and isolated synthetic SUMO demo remain separate from genuine providers, field dispatch and physical signals.

4 December added bounded/cancellable public receipt reads and forget/retry; one-shot location cancellation/manual-edit/role guards and fresh confirmation; safe missing-reference recovery with unavailable navigation, scoped orphan consent/reservation cleanup and ownership-safe cancellation; facility-card focus/history retention and crew keyboard coordinate links. [Current TEST walkthrough](V5_TEST_WORKSPACES.md) replaces assumptions from old milestone guides. The original research path is unchanged.

## Latest publication and verification

Cloud-only `/workspace/CityBrain`, feature branch `feature/citybrain-v5-showcase`, clean fetched base `2ba68a9c55cbd17a8a04de446f4cd66938e4f38b`. Each verified increment is committed/pushed independently and checked with ls-remote plus fetch before continuing:

| Increment | Verified publication |
| --- | --- |
| Public receipt recovery | `bc9854c7c79873111ad868bb3a4638b0c9cfdeff` |
| One-shot location lifecycle | `3b0d891f073d268f5618f132f45e13e7b2bf6a64` |
| Retained-reference recovery | `9d815f505c88ee2ceafa09cfed2031f1c8307088` |
| Keyboard focus/current walkthrough | Containing commit; independently verify after push and report in chat |

Final full pytest: **594 passed / 1 failed**, 111.41 s, solely `tests/test_chennai.py::test_historical_integrity`. Final focused mission/transport/crew/GPS/HTTP/boundary/store/operator/retained cases: **55 passed**, 20.91 s. Ten legacy scripts passed after backend changes. Final source passed thirteen offline browser workflows: four-role lifecycle, public receipt, one-shot location, crew sharing recovery, connection faults, retained-data recovery, keyboard forms, operator conflicts, sign-in guards, HERE replay, live Cesium/SVG, mission diversion and isolated signal recording. Zero page errors/genuine provider requests; relevant 390/800 px screenshots inspected.

One matrix attempt failed its final shared-page receipt lookup after the mission successfully completed: the old checker assumed receipt survived sign-in. It now asserts clearing, privately retains/re-enters the receipt and still requires COMPLETED; reviewed rerun passed. No runtime source changes were needed for this checker correction. See [daily report](V5_DAILY_20261204.md) and [sanitized evidence](v5-daily-20261204-evidence.json).

## Exact next checkpoint

1. Inspect and preserve local edits, fetch safely, resolve actual remote head; never reset or force-push. No intentional unverified runtime edits remain after delivery.
2. Improve operator resource ranking/selection: current primary ranking output is raw JSON. Build readable, provenance-labelled selectable TEST resource cards and recoverable directed-road selection for fleet/mission ambiguity, retaining explicit human assignment and transaction-time availability/reachability checks. Inspect actual code/API before changing it.
3. Audit larger retained graph inputs offline against the 781-edge pilot: legal direction/turn/access/connectivity, geographic bounds and performance. Prepare a separate reviewable coverage/import contract before widening routing. No downloads, paid access or claims of citywide/field validity are inferred.
4. Reconcile the M1–M7 acceptance matrix against pushed evidence, expand only uncovered keyboard/retention/concurrency/device cases, and keep physical-device/accessibility/clinical/provider limits explicit. Basic emulated/keyboard checks do not establish a complete audit or field validation.

Keep completing multiple independent milestones within execution/usage limits and checkpoint before substantial work. Remaining session capacity was reserved for verification/publication/handoff after four increments, not an account-credit exhaustion claim. No automatic purchases or automation changes.

## Recovery invariants and external gates

Public reads never replay reports, omit role Authorization and clear obsolete timelines. Save the receipt privately: sign-in/logout forget it. Native one-shot location cannot be physically cancelled; obsolete results are ignored. Crew sharing remains separately consented. Missing retained rows never create arrival, restore data or silently resume a mission; orphan resources remain unavailable until fresh manual input. Explicit operator cancellation releases only a currently owned resource. Retention duration is unchanged.

Historical baseline: **2172 expected / 24 retained / 2148 missing**, zero extra/hash/size differences. Prior audit found 604 matches inside compact archives, 1544 unavailable, no configured external store. Frozen manifest SHA `1bf2510c2b84d2f0373f2add1745d606905daa97239f990fbd87dba6ebe8459e`, archive `1651c211117c5fc3a4c2cfa3ad7df47affe43dc9922ab7ccd9b604181d85d96e`. CLI exits 1; never skip/weaken validation, extract/overwrite evidence or regenerate studies.

PR [#14](https://github.com/arghsahai/CityBrain/pull/14) remains externally merged/closed since 1 December, base `feature/citybrain-v42-here-traffic`. It cannot be maintained Draft; no reopen, replacement, retarget, merge or auto-merge authorized. Continue feature work and disclose this publication gate.

Provider licensing/budget, institutional fleet/identity/facility feeds, entrances/field ETA, wider routing and Chennai-signal contracts remain external gates. Physical actuation prohibited; ETA never proves arrival. Main, original Core/agents/planner/executor/networks/research, frozen manifest/validator and automation unchanged; no paid requests or credential publication.

Prior history: [4 December archive](V5_PROGRESS_ARCHIVE_20261204.md), [3 December report](V5_DAILY_20261203.md), [3 December archive](V5_PROGRESS_ARCHIVE_20261203.md), [2 December report](V5_DAILY_20261202.md). Archived partial entries are superseded by verified successors.
