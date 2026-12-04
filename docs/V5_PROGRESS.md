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

## 4 December active checkpoint

Cloud ready/connected, published source version matches revision 2. Clean feature branch fetched at 2ba68a9c55cbd17a8a04de446f4cd66938e4f38b, no divergence. PR14 still externally merged/closed; no PR mutation/replacement. IN_PROGRESS milestone 1: bounded public receipt reads, selection generations and retry/forget behavior. Actual code has duplicate raw fetch paths, a busy flag that can remain stuck, and stale failure responses that can replace a newer receipt. Plan: reuse eight-second API helper without Authorization, add cancellation/generation guards, clear selected history on changes/failures/forget, one manual/automatic path with keyboard feedback, and browser regressions for timeout/late results/private projection. Affected app.js/missions.js/workspaces.js/index.html and new offline citizen browser checker. Baseline full suite /tmp/v5-daily-20261204-baseline.log running. Next: implement, browser/full/focused checks, review, independently commit/push; then one-shot location lifecycle and other unblocked acceptance. Historical evidence unchanged; genuine providers disabled.

4 December milestone 1 checkpoint: new receipt browser passed actual eight-second timeout/retry, offline recovery, delayed success/failure, A→B→A selection, forget while pending, keyboard status check and omission of Authorization even when signed in as operator. Zero report POSTs, page errors, external/provider requests; 390/800 px. Current read cancellation uses shared timeout helper; obsolete requests cannot update status/history or unlock newer requests. Logout/sign-in forget capability; transient global state failure cancels display but retains receipt for retry. Baseline full 586 passed / 1 historical failure (86.14 s). Focused/full/four-role checks now running before independent publication. Next: inspect diff/screenshot, record actual results and commit/push, then one-shot location result lifecycle.


## 4 December milestone 1 — VERIFIED

Public receipt reads use one bounded/cancellable path with explicit unauthenticated requests, generation guards across receipt/role changes, timeout/error clearing, retry, keyboard Enter and forget-from-tab. No automatic report resubmission. Read promises cannot remain stuck indefinitely or replace newer status after A→B→A selection. Login/logout forget receipt; temporary outage preserves the key for explicit retry. Backend minimal state/time projection unchanged.

Full suite 586 passed / 1 unchanged historical failure (84.36 s), focused mission/HTTP/boundaries 25 passed (10.54 s). Receipt browser passed delayed success/failure/forget, actual eight-second timeout, outage retry, no Authorization header and zero report POSTs, 390/800 px. Existing four-role browser passed both legs, acceptance, citizen polling and revocation; no page errors/external/provider requests. Screenshot/diff/syntax inspected. Historical CLI exits 1 with same 2172/24/2148 and frozen hashes. Containing commit is milestone 1; independently verify after push. Next: one-shot location callback cancellation/manual-edit/role guards and consent/validation/browser coverage.

4 December milestone 2 IN_PROGRESS: milestone 1 independently published/verified at bc9854c7c79873111ad868bb3a4638b0c9cfdeff by ls-remote/fetch; clean tree. Target one-shot citizen location lifecycle. Actual getCurrentPosition callbacks can overwrite a later manual pin/coordinate edit or survive role changes; browser permission waits are not bounded by its position timeout. Plan: explicit cancellable selection generation, manual/role/pagehide invalidation, 12-second UI deadline, finite/current/in-pilot fix validation and confirmation reset on coordinate edits. Keep manual fallback and crew streaming separate. Affected app.js/index and new offline location checker; no server/provider behavior expansion. Next: implement, actual denial plus emulated late/invalid/timeout/keyboard tests, full/role regressions, review and independent push. Then inspect remaining retention/keyboard acceptance.


## 4 December milestone 2 — VERIFIED

One-shot location requests are explicitly cancellable in the UI, bounded by a 12-second deadline including permission waits, and invalidated by manual pin/coordinate changes, report submission, role changes and page exit. Late callbacks cannot overwrite current coordinates/feedback. Browser getCurrentPosition itself is not physically cancellable; obsolete results are ignored. Finite/current/in-pilot fixes only; reported accuracy remains unverified. Coordinate edits/start selection clear report confirmation. Crew streaming remains independent, no automatic location request/retry/report.

Location browser passed actual Chromium denied permission plus emulated manual/replacement/invalid/stale/outside/timeout/logout/reload cases and keyboard cancel, 390/800 px; zero report POSTs/errors/external/provider calls. Full suite 586 passed / 1 known historical failure (89.20 s); four-role/GPS journey and receipt regressions passed after integration. Syntax/diff reviewed. Next after remote verification: reproduce and fix safe recovery when retained mission/incident/fleet references are missing; no automatic clinical/arrival/availability inference or historical restoration.

4 December milestone 3 IN_PROGRESS: milestone 2 remote independently verified at 3b0d891f073d268f5618f132f45e13e7b2bf6a64; clean tree. Target missing retained references without changing retention duration or restoring evidence. Inspected Store.prune and mission/crew flows: a missing fleet/mission row can break the entire queue, CANCEL assumes the fleet exists, and cancelling an old mission can incorrectly release a newly recreated resource. Plan: regressions first; explicit UNAVAILABLE recovery for broken references, per-role orphan cleanup that keeps availability false and stops consent, guarded terminal release, and clear UI/operator cancellation path. Preserve ownership, legacy acceptance, minimal public projection and manual recovery; never infer arrival/availability or recreate data automatically. Affected live missions/crew/server, dashboard mission view and new retention tests/browser. Next: reproduce, implement, focused/full/browser checks, independently publish; then broader keyboard acceptance.

Milestone 3 checkpoint: five regressions reproduced missing-reference failures before fix. Reference diagnostics now mark routes UNAVAILABLE without changing lifecycle state or inventing arrival; GPS consent is stopped. Operator queue returns healthy missions independently. Scoped orphan cleanup cancels only the orphan TEST reservation/consent, preserves old position timestamps and keeps availability false; explicit manual reset is required. Explicit cancellation releases only a resource still owned by that mission, never a recreated/reassigned one. Retention duration unchanged; no data auto-restoration or auto-resume. Initial focused suite passed 35 cases; expanded ownership case rerun pending. Retained-data browser passed navigation/sharing stop, healthy queue, operator cancel and manual orphan recovery at 800/390 px. Minor terminal recovery-message correction and added assertion are in final rerun. Next full/role/focused/browser/legacy validation before independent publication.


## 4 December milestone 3 — VERIFIED

Missing incident/fleet/assignment references now produce explicit route UNAVAILABLE recovery without inventing lifecycle transitions, arrival or data restoration. Healthy operator missions remain independently visible. Consent is stopped; orphan cleanup is scoped and transactional, removes invalid TEST reservations, preserves old position timestamps and keeps resource availability false until fresh manual input. Explicit operator cancellation still releases a currently owned resource, but never touches a recreated/reassigned resource. Recovery does not auto-resume if rows reappear; operator cancellation/recovery is explicit. Retention period and original research unchanged.

Five new regressions failed before fixes; expanded retained/ownership/consent/reservation tests pass. Focused retained/mission/crew/transport/operator/GPS: 36 passed (11.55 s). Full: 594 passed / 1 historical failure (90.32 s). Retained-data and full four-role browser passed at 800/390 px; manual orphan reavailability, consent stop, healthy queue and no arrival inference verified. Ten legacy scripts passed. Recovery screenshot, syntax and diff reviewed. Next after independent publication: keyboard paths across crew/hospital and focus/history retention when facility cards update, followed by final regression/report checkpoint.
