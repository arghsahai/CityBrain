# CityBrain V5 development checkpoint

Updated: 3 December 2026 (Asia/Kolkata). Read [V5_ROADMAP.md](V5_ROADMAP.md) and [../AGENTS.md](../AGENTS.md) before resuming. Overall status: **IN_PROGRESS**, not full showcase completion.

## Current implementation

Four dedicated TEST workspaces share persistent missions, scoped crew/facility roles, consented browser location and manual positions, explicit route approval/arrivals, structured assessment, mission-specific hospital acceptance, both navigation legs and cancellation/completion. Existing explainable traffic replay/diversion and same-hospital continuity remain supported. The separate reviewed synthetic SUMO controller/matched demo and declared recording panel remain isolated from live/Chennai/physical signals.

3 December added session-bound location callbacks and conditional stops, denied-permission/pending-start/reload recovery, bounded connection retry and uncertain-write handling, atomic nested SQLite audit/mission writes, interruption rollback, operator conflict/current-state refresh, sign-in generation protection and basic keyboard skip/focus/startup guards. These are verified engineering increments; partner/clinical/field capabilities are not claimed.

## Latest publication and actual verification

Branch: `feature/citybrain-v5-showcase`, repository `arghsahai/CityBrain`, Cloud-only `/workspace/CityBrain`. Fetched clean base `8c508b05f67d4e29d813ce85b45246f2bf5dadd0`. Published increments independently verified with ls-remote and fetch before continuing:

| Increment | Published SHA |
| --- | --- |
| Location-sharing lifecycle | `394eedd10474fa4e8d0321223571eea68e47bffb` |
| Connection/uncertain actions | `872753b151971cb34301b3b1afef85b339df34c3` |
| Atomic decisions/operator conflicts | `ca279dfddf65cc27820b8fbafc4c88051b680f6a` |
| Sign-in generations/basic keyboard | Containing commit; independently verify remote after push and report in chat |

Final full pytest: **586 passed / 1 failed**, 86.66 s; solely `tests/test_chennai.py::test_historical_integrity`. Final focused store/operator/GPS/crew/HTTP/boundaries: **33 passed**, 17.38 s. Earlier transaction-focused 23 passed. Ten legacy scripts passed after the transaction fix. Final offline browser workflows passed: role lifecycle, location recovery, connection faults, competing operators, auth/keyboard, mission diversion, HERE replay, live Cesium/SVG and isolated signal recording. Zero page errors or genuine provider transactions; relevant 390/800 px screenshots inspected. Auth/keyboard checker ran on final runtime source before final suite; others were rerun afterwards. See [V5_DAILY_20261203.md](V5_DAILY_20261203.md) and [evidence JSON](v5-daily-20261203-evidence.json).

Known failures were reproduced before fixes: nested put/delete/prune committed outer transaction; interrupt left it open; late sign-in success restored an old role after logout (server authorization still rejected privileged requests). Regressions verify fixes; no skipped assertions or historical failure suppression. Browser harness setup/timing corrections are recorded in the daily evidence.

## Next exact checkpoint

1. Inspect/preserve any local changes, fetch origin and safely fast-forward only. Read the daily evidence and actual code before adding work. No intentional unverified runtime edits remain at delivery.
2. Public receipt reads still use separate raw fetch paths: add bounded request/retry and stale-response/receipt-selection protection without exposing anything beyond existing recorded state/time capability projection. Preserve duplicate-report and private-receipt semantics; never auto-resubmit an uncertain report.
3. Guard one-shot citizen geolocation results against intervening manual pin/role changes; keep consent explicit and manual alternatives. Expand keyboard/form acceptance across crew/hospital and state/restart/retention cases only where not already covered. Current basic keyboard checks are not a complete accessibility or physical-device audit.
4. Prepare wider graph validation from retained local inputs while preserving the 781-edge pilot, legal direction/turn/access and truthful coverage. No provider/download/spending authorization is inferred. More varied isolated demand can extend simulation evidence without claiming field benefit.

Keep completing multiple independent milestones within limits, independently testing/committing/pushing each. Skip unchanged external gates; do not buy credits. Remaining session capacity was reserved for final review/publication/handoff after four increments, not an account-credit exhaustion claim. Automation unchanged.

## Durable blockers and preservation

Historical baseline: **2172 expected / 24 retained / 2148 missing**, zero extra/hash/size differences. Missing paths were ignored/uncommitted; 604 matching paths inside compact archives, 1544 not found; no configured external store found in prior audit. Manifest SHA `1bf2510c2b84d2f0373f2add1745d606905daa97239f990fbd87dba6ebe8459e`, containing archive `1651c211117c5fc3a4c2cfa3ad7df47affe43dc9922ab7ccd9b604181d85d96e` unchanged. Standalone CLI exits 1. Never extract/regenerate/edit evidence or weaken/skip validation.

PR [#14](https://github.com/arghsahai/CityBrain/pull/14) was externally merged/closed on 1 December before these runs; base `feature/citybrain-v42-here-traffic`. It cannot remain Draft. No reopen, replacement, retarget, merge or auto-merge authorized; report the publication gate and continue the feature branch.

Provider licensing/budget, institutional identities/fleet GPS, clinical availability/entrances/field ETA, wider routing and Chennai signal contracts remain explicit external gates. TEST browser measurements/replay are distinct from institutional feeds. Physical signals prohibited, ETA never proves arrival. Main, original Core/agents/planner/executor/networks/research and automation remain unchanged; no paid requests or credential publication.

Older checkpoint history: [archive](V5_PROGRESS_ARCHIVE_20261203.md), [2 December](V5_DAILY_20261202.md), [session 2](V5_SESSION_2.md), [roadmap](V5_ROADMAP.md). Archived IN_PROGRESS entries are historical, not resumable pending work after their verified successors.
