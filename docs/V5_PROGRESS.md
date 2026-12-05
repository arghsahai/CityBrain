# CityBrain V5 current checkpoint — 6 December 2026

Overall showcase **IN_PROGRESS**. Planning target **15 December 2026 IST**, conditional on remaining verification/external gates; no fixed milestone cap or automatic credit purchase. Development remains exclusively published CityBrain-V5-Cloud, /workspace/CityBrain, feature/citybrain-v5-showcase. Neither automation changes; PR14 is externally merged, no replacement authorized. No main/history/merge/force-push/provider/physical operations.

## Independently published this sprint

- d7418e1449d08520e1db2c4cc14f374a6a0de883: real release plan/account attribution proof; documentation preparation, not product implementation.
- 1c8a5ee0a3a03f55daee81bd60364fc2cdbd8cdb: control selected-mission next actions/six sections/fleet focus/advanced recovery.
- 464fb30d45a9e0fea81f84a0e48b076a0eb7e2ec: citizen map reporting/private receipt and crew navigation/recovery simplification.
- 54722d82a74c3a6962e64ee826e359f551844e03: hospital incoming/accepted/history/editor and reproduced approved-remaining-ETA projection fix.
- 56c6779e84ef9b8337a4786088ae82f427f63899: explicit reviewed4,672-road fresh TEST profile,781 pilot default/selectable, strict semantics/alignment/names/restriction gates, unmatched Tagore excluded and reachable TEST facility seeded. Independently pushed/ls-remote/fetch verified.
- 998e1b086314088b79d8190d60109014caec7808: actual directed-road picker/no automatic replay plus reproduced pending-mission-selection fix; independently published and re-fetched at session start.

## Actual current verification

Fresh baseline on998e1b0: full pytest **668 passed /1 historical failure**,128.81s. All17 offline browser workflows have passing executions (16 direct, GPS recovery harness retry); affected six rerun after selector correction, final picker on both graphs passes,36 focused HTTP/mission/crew pass13.16s, ten legacy scripts pass; pilot and expanded full shared-role both-leg closure/reopening/exact-review/arrival/assessment/acceptance/release rehearsals pass. Expanded/profile/graph/launcher focused29 pass,14.70s. Meaningful four-role390/430/800/1440 light/dark captures inspected; screenshot label correction refreshed expanded matrix. Full suite is **not green**.

Historical validator actually fails unchanged:2172 expected/24 present/2148 missing; extras/hash/size mismatch0. Container1651c211117c5fc3a4c2cfa3ad7df47affe43dc9922ab7ccd9b604181d85d96e, manifest1bf2510c2b84d2f0373f2add1745d606905daa97239f990fbd87dba6ebe8459e.604 archive path matches/1544 not found. No extraction/regeneration/frozen-manifest/validator/skip/xfail changes.

## Stable findings

| ID | Component / acceptance | Current status |
| --- | --- | --- |
| F-UI-01 | Control valid actions, selected context, recovery and readable resources | Verified in1c8a5ee;102-control audit plus dynamic groups |
| F-UI-02 | Citizen/crew readable primary workflow, numeric recovery, consent/privacy/position safety | Verified in464fb30; meaningful actual browser/screenshots |
| F-UI-03 | Hospital groups, qualification/expiry/reservation and editor/focus | Verified in54722d8 |
| F-ETA-01 | Facility remaining ETA must match current approved recommendation | Resolved in54722d8; stale/pending guards |
| F-NET-01 | Explicit safe wider graph, pilot regression, reachability/alignment/performance | Verified bounded retained TEST integration at56c6779; citywide/complex restrictions/entrances/field gates remain |
| F-ROAD-01 | Recover actual mission ambiguity without typing IDs or guessing/replaying writes | Verified at998e1b0 on pilot/expanded: actual candidates/geometry arrow, no POST on selection/confirmation, explicit rank/manual-position retry, credential/generation/mission/coordinate/resource fences, keyboard/dismiss/logout |
| F-SELECT-01 | Mission selector changes during pending request must refresh read context without unlocking writes | Reproduced old selectedMission retained; fixed and delayed400 regression passes; mutation remains locked |
| F-UX-04 | Finish four-role contextual empty/loading/offline/error and accessibility acceptance, remove remaining redundant account presentation | Partial; next coherent increment: compact authenticated account panel with explicit account-switch recovery and always reachable logout, preserving same-token/auth/GPS tests. Full product acceptance still pending |
| F-AUTH-01 | Intended authentication, legitimate attribution, push and fresh restoration | Partial: connector krishnaverma2025-byte pull/push, actual GitHub author+committer verified; repo author krishnaverma2025-byte <krishna.verma2025@vitstudent.ac.in>. CLI subhashinitunes0110 remains explicit authorized fallback; published account migration/restore persistence unverified |
| F-ACCESS-01 | Supported private preview/native install/macOS execution | External capability gate; SSH22 only, prior shared browser infrastructure failure. No guessed tunnel/public exposure |
| R-ARRIVAL-01 | Exact approval/forward progress/explicit arrival | Resolved at a81d221; preserve |
| R-REPLAY-01 | Actual saved cancellation/failure/passage/read-back ages | Resolved at67f32f5; preserve |

## Exact next action

Active master session: clean fetched latest998e1b0 on published Cloud revision2. No other active development work found. Baseline auth/uncertain-write/GPS/road-choice/hospital browsers pass; pilot and expanded shared-role baseline rehearsals in progress. Do not call earlier counts freshly executed. No production changes before baseline browser completion.

F-UX-04 first increment IN_PROGRESS: reproduce full sign-in form after authentication, then add compact role/scope panel, explicit native account-switch disclosure, always accessible logout, pending/invalid/focus states and same-token/generation safety. Planned affected files dashboard/live account/app/static/style, existing native disclosure helper, focused auth/keyboard/recovery and new real account browser captures. Checkpoint after meaningful steps. Next exact action: finish baseline/before captures, implement account presentation without changing authorization or hiding safety cleanup, then verify/publish independently and continue remaining internal acceptance. Account/preview/macOS/native gates unchanged; do not retry them without new capability.

No active user-facing server/private preview. Launcher defaults: `python -m citybrain.live.test_launcher`; four loopback routes/control first, credentials only private0600 access file. Optional wider profile instructions in V5_ROUTING_PROFILES.md. Native interactive Cloud/device installation and user-run macOS remain unverified. PWA public-only shell/browser cache verified; no private caching/offline POST/replay. Retained expanded passenger proxy is bounded TEST coverage, not real emergency/clinical navigation.

Details/evidence: [sprint report](V5_SPRINT_20261205.md), [control inventory](V5_UI_CONTROL_AUDIT.md), [release plan](V5_RELEASE_PLAN.md), [launcher](V5_TEST_LAUNCHER.md). Earlier chronological attempts/failures preserved in [sprint archive](V5_PROGRESS_SPRINT_20261205_ARCHIVE.md) and V5_PROGRESS_ARCHIVE_20261205.md. No failed attempt is counted as a pass.


6 December increment1 verified: compact four-role account/scope, native explicit switching, direct logout, pending/invalid/reconnect/focus and generation safeguards.21 focused pytest, six existing browsers and new account workflow pass;32 final sanitized captures inspected (hospital caption targeted update). No source changes to GPS/providers/research. See V5_DAILY_20261206.md and V5_ACCEPTANCE.md. Publish containing increment and independently verify remote, then inspect F-NET-02 restart/profile identity and concurrency before implementing; broader F-UX-04 remains partial.

Account independently pushed/ls-remote/fetched at6a348e1973d8c0658a8505d4f1d69137a48a2315. F-NET-02 reproduced before fix: an active pilot database opens under4672-road graph with its prior APPROVED recommendation ID intact at startup; no graph/store binding exists. Next increment binds the actual routable topology/geography/names/bounds/profile to private store metadata, serializes first binding, preserves metadata across retention, rejects incompatible/nonempty-unbound stores without deleting/migrating data. Keep fresh launcher databases/defaultpilot and same-profile restart compatibility. Add real pilot/expanded restart, tamper, legacy refusal and concurrent first-binding/routing/traffic/closure tests before publication. No original networks/research changes.


F-NET-02 binding verified in containing increment:49 focused tests, full685/1historical144.60s, ten legacy, retained/operator browsers pass.17 new cases preserve both-profile both-leg approved/accepted state, reject foreign/tampered/unbound data without deletion, retain metadata, preserve caller rollback, serialize competing first binds, and exercise concurrent expanded routes plus expanded-only closure/reopen matching. Two fixture/integration failures and corrections retained in daily report. Both current full-role rehearsals completing; require successful results and push/fetch/ls-remote before advancing. F-NET-03 next: actual endpoint replacement can leave an old browser map loaded; reproduce and add context fence/reload recovery while allowing GPS stop/logout. Then remaining citizen loading/submission/onboarding/a11y.

Persistence independently pushed/ls-remote/fetched at1bf7ab4cbac5bec71dee8450f0a3398771c01f11. F-NET-03 reproduced using actual loopback server shutdown/replacement on the same port with same private TEST operator credential and a fresh expanded store: after refresh, old tab stays enabled with cached pilot map although geography endpoint reports expanded. Next increment: public routing fingerprint in geography/API headers, pre-mutation mismatch rejection for supplied context, client response fence before applying state, explicit map-paused/reload recovery and cleared private state; preserve no-header legacy clients, Host/Origin/auth, GPS-stop/logout and no replay. Add real endpoint replacement GET/POST/late-auth tests and inspected reload captures before publication.


F-NET-03 verified in containing increment:21 HTTP/GPS passes, six relevant auth/connection/recovery/account/location/PWA browsers, actual endpoint replacement reads/writes/missing-success-header and16 inspected responsive recovery captures. Original map/private session cleared, context gates precede mutation, explicit reload/re-authentication, no replay. Fixture/reload-wait failures corrected without weakening assertions. Publish/verify independently, then reproduce F-REPORT-01 pending citizen submission/draft handling; retain uncertainty/receipt/auth/location gates. Final full suite/browser/SUMO/legacy/historical matrix after remaining implementation.

Network context independently pushed/ls-remote/fetched at1603af53971c3c419fdb56368cf0e82409b63f64. F-REPORT-01 reproduced on actual citizen UI: first committed response delayed, second report accepted meanwhile, then late first response overwrites newer private receipt. Next coherent increment: in-flight report gate/loading/error state, immutable submitted draft and preserved newer edits, ticket+auth generation/pagehide fences and retained central uncertain-write protection. No automatic replay/cancellation/success claims. Add actual delayed submission/duplicate/role replacement/BFCache/offline browser regressions and relevant captures before publication; don't redo existing receipt-read safeguards.


F-REPORT-01/02 verified in containing increment: actual delayed report/new receipt replacement reproduced and fixed; in-flight/generation/pagehide/uncertainty gates and newer draft/focus preservation. Backend fault/limit orphaning reproduced (4 failures), fixed via atomic public report+mission+audit;45 focused passes18.01s and new committed-response quick browser passes after backend change. Seven existing workflows have passes including current crew retry after status-copy assertion update.32 final states inspected; report live status outside inert form, bounded four-role AX name audit passes. Details/failures in daily report. Publish/verify independently, then first-use role guide using existing launcher, followed by final full/current browser/legacy/SUMO/PWA/historical/visual matrix and concise acceptance reconciliation. No arbitrary milestone cap or complete-product claim.
