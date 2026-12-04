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


## Extended product session — in progress, 4 December 2026

Starting revision: 12ba63958ab89c2504cd80148621d2fb0fb89079, clean and fetched. User explicitly authorized retaining existing Cloud authentication if switching is unavailable. Connected krishnaverma2025-byte has repository write permission, but Cloud gh uses subhashinitunes0110 and has no saved Krishna CLI login; inherited author remains Krishna Verma <krishnaverma8839@gmail.com>. No successful account migration or published authentication change is claimed. Both automations remain unchanged per user instruction.

First target: reproduce and fix uncertain-write acknowledgment, authentication-generation ABA races, receipt navigation privacy and immediate cross-controller FAILED_SAFE abort. Affected app.js/workspaces.js/demo.py and regression tools/tests. Then devote the main implementation effort to map-first role interfaces, beginning with crew navigation, actual responsive screenshots and practical launcher/access. New product acceptance is mandatory; backend passing alone is insufficient. Current work is unverified until the following checkpoint records actual checks.

### Verified increment A — session and simulation safety

Central API write gate and capture-phase action guard now retain uncertainty across reconnect/sign-in/sign-out until full state/role views refresh and the user acknowledges the presented result. Cleanup GPS stop/logout and read refresh remain available. API successes and failures carry authentication generation as well as credential; obsolete results cannot run caller side effects or clear a replacement same-token session. Receipt pagehide and persisted pageshow clear field/display and abort old reads; explicit private recovery remains supported. First terminal SUMO controller failure breaks the controller loop immediately, before later controllers or simulation advancement, without a restoration claim.

Executed: focused actual-SUMO tests **9 passed** (17.19 s); updated connection and authentication browser regressions passed with zero page errors/external/provider calls. Actual same-token delayed HTTP success and 401 failure were discarded after logout/re-login. Full pytest **595 passed, 1 failed** (95.40 s), only tests/test_chennai.py::test_historical_integrity, known missing-evidence baseline. No evidence extraction, regeneration, manifest/validator changes or external requests. Diff and JS syntax reviewed. Baseline visual capture produced 56 sanitized screenshots in /tmp/v5-visual-before-3; visual harness is uncommitted preparation for the next increment, not redesign completion.

Next: implement the original map-first design system and flagship crew navigation, then citizen/hospital/control contextual workspaces and resource cards. Inspect actual after screenshots at all required widths/themes, resolve regressions, and checkpoint independently. Account migration remains incomplete with user-authorized existing Cloud identity fallback; automations unchanged.

### Verified increment B — visible map-first product transformation

Safety increment independently pushed/verified at 6e984f841f356e55057ee376825ff357f0b8be22. Implemented a shared original light/dark design system and substantial four-role UI transformation, with flagship crew map/HUD/route-fit/zoom/recenter/north/contextual actions/assessment; cleaner citizen reporting/private timeline; facility identity/capacity/capabilities/freshness/reservation cards and prioritized incoming decisions; control operations navigation, advanced legacy route disclosure and readable selectable resource recommendations. Rank responses add actual distance, position and source only for authorized operators. Selection focuses/highlights actual coordinates and never assigns. Snapshot/role changes clear private focus; polling preserves deliberate camera zoom and avoids reparenting focused controls needlessly. Private receipt references are masked or shortened in visual evidence.

Actual validation: full pytest **596 passed, 1 historical failure**, 136.25 s; **13/13 existing browser workflows passed**, ten legacy scripts passed; new 64-capture visual workflow passed (8 meaningful states × 4 widths × 2 themes), zero page errors/external/provider calls and no horizontal document overflow. Reviewed full captures/contact sheets and corrected fitting, provenance, label readability/collision, assessment hierarchy and invalid crew controls. Stronger lost-ASSIGN-response regression passed: authoritative assignment remains, second mutation blocked via API/control until acknowledgment. Source syntax/diff reviewed. Historical CLI exits 1, 2172/24/2148, zero extra/hash/size differences, unchanged manifest/archive SHA256. See V5_VISUAL_REPORT_20261204.md and committed sanitized matrix. Overall redesign remains PARTIAL, not completed acceptance.

Next checkpoint: finish the already prepared disposable TEST launcher (citybrain/live/test_launcher.py, tests/test_test_launcher.py, docs/V5_TEST_LAUNCHER.md; currently separate uncommitted increment, focused 3 tests passed), then public-only PWA shell. New offline/icon/manifest/worker files are preparation, not yet wired or verified. Private native preview remains externally blocked: current Cloud portals SSH22 only; no open_cloud_preview tool. Do not invent public CLI support or expose/bind publicly. Continue wider routing pipeline and richer actual SUMO replay when capacity permits. Automations and Git account unchanged under explicit fallback.

### Verified increment C — disposable TEST launcher and practical access

Product increment independently pushed/verified at 949b03c (full SHA verified by ls-remote/fetch). Added `python -m citybrain.live.test_launcher` (`--check`, `--port 0` supported). Initializes one new private temporary SQLite session, two actual available MANUAL_TEST resources, fresh facility report/capabilities and scoped temporary role credentials through existing supported setup APIs. Four URLs/control first and private access-file path only in logs. Private directory 0700, access/database 0600; genuine provider transport never constructed, even with HERE keys in environment. Ctrl-C/SIGTERM removes the session; port-conflict failure cleans only its own directory.

Focused regression **3 passed** (1.25 s): role authentication/read access on a real loopback server; exact private modes; offline provider default; unrelated-file preservation on conflicting port; real subprocess startup, no tokens in stdout and graceful SIGTERM cleanup. This is Linux Cloud verification; Apple Silicon installation/browser behavior remains untested. Documentation supplies exact sign-in/manual two-leg walkthrough, offline closure/reopen/review, private access limitations and macOS user-run alternative without inventing codex CLI capability. No public service, Host/Origin weakening, Cloud publication or account migration is claimed.

Next: wire and verify the prepared public-only PWA shell. Then continue unblocked routing-import and simulation presentation scope where execution capacity permits; overall showcase incomplete.

### Verified increment D — public-only offline/PWA foundation

Launcher independently pushed/verified at 72dfaef5ea326a5a1b993c564c53f75f2179e13e. Added original CityBrain route/cross PNG icons, standalone web manifest, mobile standalone safe-area rules, service-worker registration and a dedicated truthful disconnected shell. Explicit cache allowlist contains only offline.html, public CSS, manifest and icons. No application HTML/private API/credential/receipt/GPS caching, background sync, mutation interception, automatic submission or retry. Native OS installation remains untested, so PWA foundation is implemented but cross-platform install acceptance is incomplete.

Actual offline Chromium regression passed: registered/controlled service worker, authenticated state read then disconnection/reload, exact five-public-resource cache inventory, private API unavailable offline, no local/session storage, no POST/replay, reconnection requires fresh login, zero page errors/external requests. Screenshot inspected (v5-visual-20261204/offline-shell-390.png). HTTP/boundary/launcher focused **18 passed** (8.70 s), source syntax/diff reviewed.

A fresh disposable TEST server is running on Cloud loopback 8784 with private credentials outside the repository. Shared-Chrome opening actually failed at infrastructure startup (“the gaas-browser node_repl sandbox cannot be disabled”). SSH22 is configured; HTTP preview and native forwarding tool are unavailable. No public exposure or guard weakening, no actual interactive user preview claimed. See V5_TEST_LAUNCHER.md for supported local command/private credential handling and user-run Apple Silicon instructions (Mac execution untested).

Next: separate reproducible larger-network import/validation pipeline using retained OSM input; preserve the 781-edge pilot unchanged and disclose that larger licensed input remains absent. Do not stop merely after PWA foundation.

### In-progress routing checkpoint

PWA increment independently pushed/verified at f410931361d5d6f12ef6abe02afb97e618d274bd. Separate import tool and eight regressions now run against actual retained OSM, without changing the application graph. Initial raw import exposed 785 restricted roads and geometry beyond the requested boundary; conservative access/conditional filtering plus repeated complete-edge boundary pruning now produces 4672 directed edges, largest SCC 3082, with explicit disconnected components. Available one-way/node-turn checks, index/coordinate alignment and three separated legal routes passed; no activation. Next: final focused validation, document artifact, review/push, then richer isolated replay visualization if capacity remains.

Final broad pytest executed **607 passed / 1 known historical failure** (91.04 s). One attempt to repeat the browser matrix reused existing output directories and failed at harness initialization, not application assertions; corrected to fresh output paths for the final rerun. Previous 13-workflow product matrix and PWA/new visual checks remain separately recorded; do not count the failed repeat as passing.

### Verified increment E — separate wider retained-network import

Implemented explicit licensed local OSM import outside the repository, conservative private/prohibited/conditional-direction/access exclusion, complete-shape boundary pruning including rebuilt junction endpoints, legal directed connectivity/components, source one-way and available node-turn checks, unresolved restriction gates, full-segment spatial indexing, coordinate/road-match alignment, stable topology fingerprint and three separated route/performance samples. Eight focused regressions passed again after final conditional-direction handling; actual retained import produced **4672 directed edges**, **1568 SCCs**, largest **3082**, with zero remaining audited direction/access/turn findings, all shapes within requested bounds and no application activation. Source and pilot bytes preserved in regression. Actual road-proxy route pairs span ~5.46/4.25/2.47 km with ~4.45/3.05/1.30 ms searches; these are not field ETA/concurrency evidence.

See V5_ROUTING_IMPORT.md and v5-retained-expanded-import-audit.json for reproducible command, measured results, source/topology fingerprints, rejected roads and precise remaining input/integration gates. Generated networks/index/logs stay in fresh /tmp directories; historical experiments unchanged. Full pytest before metadata-only annotations: 607 passed / 1 historical baseline failure, 91.04 s. Diff/source and output safety reviewed. Wider import mechanism is implemented; application routing still the 781-edge pilot and citywide routing remains unverified. Next: add bounded actual saved SUMO motion/timeline playback, then reserve final verification/checkpoint/report.

### In-progress motion checkpoint

Routing increment independently pushed/verified at 5594df5930d4ded6cab0419a1045f255ac1f5fcb. Added actual owned-SUMO position/read-back samples, bounded minimal replay projection, legacy-record compatibility and read-only control-center motion/signal playback. Initial focused existing SUMO/recording **20 passed**; actual motion browser passed normal/priority selection, scrubbing preserved through polling, play/pause and logout cleanup with zero external calls. Screenshot review found label overlap/dropdown truncation/capture framing; corrected before final capture. New malformed-frame, missing-restoration-readback and launcher-readonly-recording regressions are pending final execution. Source changes remain uncommitted until final verification. Next action: focused/new/full tests, current crew/PWA/browser checks, inspect eight revised replay screenshots, checkpoint and publish. Reserve remaining execution budget for final reviewed report/remote verification, not another unverified feature.

### Verified session-lock follow-up

Final review found and fixed an additional A2 lock/counter race: clearing identity now resets the current mission-operation lock and active refresh counter; obsolete finally blocks cannot decrement the new generation or unlock/render a replacement operation. New mission operations have both generation and operation nonce. Expanded actual delayed HTTP success/401 same-token browser regression keeps a replacement action pending, releases the old action, proves the new lock/session remain unchanged, then explicitly completes the replacement. Authentication and lost-assignment-response/connection regressions both passed again with zero page errors/external/provider calls. JS syntax/diff reviewed. Committed separately from pending motion presentation. Motion full pytest is already **617 passed / 1 historical failure**, focused SUMO/recording/launcher **33 passed**, current motion/crew/PWA browser checks passed; final screenshots/docs/publication remain before declaring that increment verified.
