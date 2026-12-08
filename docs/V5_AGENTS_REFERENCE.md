# CityBrain V5 development contract

## Objective and sources

Build and verify the complete CityBrain V5 emergency-coordination **TEST showcase** described in [docs/V5_ROADMAP.md](docs/V5_ROADMAP.md). Read that file and [docs/V5_PROGRESS.md](docs/V5_PROGRESS.md) before choosing work. The roadmap preserves the project vision, four interfaces, architecture, lifecycle, feature inventory and acceptance criteria; progress records evidence, blockers and the exact resume point. Historical milestone reports remain evidence for their original revisions, not current completion claims.

## Execution and Git

- Work only on the managed **CityBrain-V5-Cloud** computer using its published saved configuration and `/workspace/CityBrain`. Saved configuration selector: `d538ea5a-3390-4357-9f66-77411ac61baa~asenvcfg_9bdaf4a2280881918eeb04239af35dbf`. Do not use the user's Mac, a local checkout or local worktree. If Cloud is unavailable, report the blocker; do not fall back locally.
- Inspect local state, fetch origin and resolve the latest `feature/citybrain-v5-showcase` before implementation. Preserve edits/commits. Fast-forward only when safe. Never reset, discard work or force-push.
- Push only with `git push origin HEAD:refs/heads/feature/citybrain-v5-showcase`. Independently verify the remote SHA using `git ls-remote` and fetch. Never modify `main`, merge PRs or enable auto-merge.
- Maintain existing Draft PR **#14**, https://github.com/arghsahai/CityBrain/pull/14, stacked on `feature/citybrain-v42-here-traffic`. While open, keep it draft and update scope/validation. PR14 was externally merged/closed on 1 December before the 2 December run; report this publication limitation and do not reopen, create a replacement/duplicate or retarget without user instruction. Continue authorized feature-branch development.

## Autonomous development loop

1. Read the roadmap and previous checkpoint, inspect actual code and current remote revision, and select the highest-priority unblocked acceptance criterion.
2. Record the in-progress target, affected files, assumptions and next action in V5_PROGRESS.md before substantial work. Maintain checkpoints after meaningful steps, including failures and partial work, so interruption is recoverable.
3. Implement a coherent milestone, add meaningful regression coverage, run appropriate checks, inspect/review the diff and fix introduced regressions. Do not count documentation or test-count changes as implementation completion.
4. Update progress with actual outcomes, evidence and remaining criteria. Commit and push **each verified milestone independently**, verifying its remote SHA. Keep unverified partial changes distinct; never present them as verified or overwrite them on resume. A necessary progress-only checkpoint commit must be explicitly labelled as such, with failing checks and incomplete work stated.
5. Continue with the next unblocked milestone in the same run. **Do not stop just because one milestone completed.** Skip externally blocked work, document its dependency and continue independent work.
6. Stop only when execution/usage limits are reached, no safe productive work remains, or all showcase acceptance criteria are verified. Reserve time to checkpoint and report. Never buy credits or automatically expand a spending limit. Do not loop on unchanged external blockers.
7. Deliver a daily report to the existing Codex chat: completed features, per-milestone commits and verified remote SHAs, checks/results, baseline failures, blockers, partial work, and exact next checkpoint. Do not claim future runs or unexecuted checks succeeded.

## Non-negotiable preservation and safety

- Preserve original research evidence, networks/scenarios and validated Core/agent/planner/executor behavior. Keep V3 simulation separate from the additive live recommendation path. Do not regenerate official experiments.
- Known Cloud baseline: historical manifest expects **2172** files, **24** present, **2148** missing; all missing paths are ignored and absent from reachable Git history. Compact archives preserve **604** missing paths; **1544** were not found. See docs/V5_CLOUD_VERIFICATION.md and docs/v5-cloud-historical-audit.json. Retained hashes/sizes match.
- Do not extract/overwrite historical evidence, alter the frozen manifest or validator, skip/xfail the integrity test, hide its failure or claim the full suite is green while it fails. Unexpected missing/extra/hash/size changes are new failures and must be investigated. Data restoration needs authentic original files and separate authorization.
- All incidents, fleets, identities and mission actions remain TEST; positions are MANUAL_TEST/USER_SELECTED, consented DEVICE_GPS_TEST browser measurements or clearly labelled replay/simulation. TEST browser location sharing is explicitly authorized by the extended-session request; partner/institutional fleet feeds remain gated. ETA never proves arrival. No automated diagnosis, patient identifiers, real dispatch or clinical certification claim.
- Do not expose credentials in source, logs, screenshots, URLs, evidence or reports. Tokens are server-controlled/scoped; no public role selection. Keep local HTTP loopback and existing Host/Origin/body/retention guards.
- No unauthorized paid/provider API requests, credit purchases or license/budget expansion. Genuine HERE/TomTom/Google access requires separate explicit endpoint/area/expiry/request-budget authorization and licensing. Defaults remain offline/disabled. Fixtures remain REPLAY/SYNTHETIC_TEST, never LIVE_VERIFIED.
- Never control physical traffic signals. Police and signal outputs remain ADVISORY_ONLY. SUMO-only signal-priority work requires a reviewed movement/clearance/restoration contract. The explicit session-2 authorization below applies to the separate reviewed synthetic fixture only; never infer Chennai or physical permission.
- A complete showcase can have clearly documented external operational gates. Never call genuine live integration, citywide routing, hospital entrances, field ETA or institutional identity verified without corresponding evidence.

## Validation and runtime

Use `export PATH="/workspace/CityBrain/venv/bin:$PATH"`. Restored tools: Python 3.12, SUMO/TraCI 1.27.1, pyproj, pytest, Playwright and `/usr/bin/chromium`. `/workspace/citybrain-cloud/START.md` contains snapshot guidance; actual current checks take precedence over old counts.

- Full suite: `venv/bin/python -m pytest -q` (run the historical test and report the documented failure separately).
- Focused tests should prove changed contracts: authorization, lifecycle, transaction/race behavior, route safety, restart recovery and UI as relevant. Do not hard-code a required pass count.
- Run the ten root compatibility scripts when integration behavior changes: test_ambulance_agent.py, test_emergency_planner.py, test_hospital_agent.py, test_models.py, test_plan_validator.py, test_police_agent.py, test_replanner.py, test_route_scorer.py, test_signal_agent.py, test_traffic_agent.py.
- Offline browser checks: `venv/bin/python /workspace/citybrain-cloud/browser_test.py tools/check_crew_browser.py --output /tmp/UNUSED-crew` and equivalent check_mission_browser.py, check_live_browser.py, check_here_browser.py. Choose fresh output paths; block external requests; never retain secrets. Inspect meaningful screenshots and check 390/800 px layouts, Cesium/SVG and logout as relevant.
- Use temporary output for non-research simulation tests; never write into historical result paths. Check Python/JavaScript syntax and `git diff --check` as relevant. Record actual revision, commands and outcomes.
- Offer previews only when useful; open only on request. Do not publish a public service or change access policies as part of daily development.

## Session 2 simulation-contract authorization

The user's session-2 request explicitly authorizes developing and validating a separate isolated SUMO priority demonstration contract instead of waiting for Chennai contracts. See docs/V5_SIGNAL_PRIORITY_CONTRACT.md. Preserve all safety requirements above: original networks/research stay unchanged; physical signals are prohibited; proposed grants remain disabled until movement/conflict/clearance/timeout/passage/restoration controller tests and read-back support them. The current contract probe only observes a newly spawned local SUMO process and is not controller or performance-comparison completion.

2 December checkpoint: the reviewed isolated controller and owned-process matched demo now have actual SUMO/TraCI regression evidence. Run interventions only through the explicit paired --matched-demo --enable-simulated-priority flags, with new output outside the repository. Default contract probe remains read-only. The optional live operator panel only reads declared local simulation replay JSON; it must never start/control SUMO or imply authenticated live/Chennai/field telemetry. Keep background-traffic tradeoffs visible. See docs/V5_SIGNAL_PRIORITY_CONTRACT.md and docs/V5_DAILY_20261202.md for current acceptance and remaining work.

For changes to browser recovery/identity/concurrency, use the offline Cloud adapter with tools/check_recovery_browser.py, check_connection_browser.py, check_operator_browser.py and check_auth_browser.py as relevant, alongside full role/mission/legacy checks. Their delayed callbacks, lost responses and paused polling are explicitly test-only; never turn them into claimed physical-device/field validation. Current concise resume point is docs/V5_PROGRESS.md; its linked archive retains prior checkpoints.

Current citizen/retention/keyboard regressions use the same Cloud adapter with tools/check_citizen_browser.py, check_location_browser.py, check_retained_browser.py and check_keyboard_browser.py. Read docs/V5_TEST_WORKSPACES.md for the current supported UI walkthrough. Preserve private receipt semantics: role changes forget the tab field; explicit lookup requires the privately retained copy. Scope all data-loss simulations to disposable TEST stores, never historical research.

## Account and product-session clarifications (4 December 2026)

Intended connected account is krishnaverma2025-byte (user clarified the Krishna connection). Cloud CLI migration is not verified. The user explicitly authorized leaving the existing account unchanged if switching is unavailable; do not silently claim migration or guess a verified email. Preserve inherited commit attribution until a verified change is authorized and possible. Never store secrets in repository files. Both existing automations must remain unchanged. PRs #12/#13/#14 are externally merged/closed; do not maintain/reopen #14 or create a replacement without separate authorization.

The map-first product acceptance in V5_ROADMAP.md is required before showcase completion. Critical asynchronous safety first, then substantial visible product improvements, actual screenshot inspection and practical TEST usability. Do not equate a passing backend workflow with a complete showcase.

## Extended product tools and resume contracts

`python -m citybrain.live.test_launcher` creates disposable private TEST state/credentials and binds loopback; optional `--signal-demo-recording` reads a saved synthetic comparison only. Read docs/V5_TEST_LAUNCHER.md before preview/access instructions. No public CLI tunnel support is established. Current browser infrastructure failure is documented; do not repeat unsupported access claims or weaken Host/Origin. The cloud source configuration and both automations were left unchanged.

New regression tools: check_visual_browser.py (four-role meaningful states at 390/430/800/1440 light/dark), check_pwa_browser.py (public-only offline cache/no POST/private-data persistence), and updated check_signal_demo_browser.py (actual saved motion/read-back, timeline controls, contrast and logout). Use the same offline Cloud adapter and fresh output paths. Inspect screenshots; passing assertions alone do not finish visual acceptance.

Separate `python -m citybrain.live.network_import` is offline/local-file only, license-explicit and output-outside-repository only. It never activates a wider graph or changes the retained pilot. See docs/V5_ROUTING_IMPORT.md for actual 4672-edge artifact and unfulfilled integration/restriction/input gates. Preserve restricted-road/boundary pruning and unresolved-turn gates. SUMO replay geometry is simulation metres on the reviewed synthetic fixture, never Chennai/GPS/live/physical telemetry. Public offline caching must never expand to application HTML or APIs/credentials/receipt/GPS data, and no report resubmission/background mutation is allowed.

Final independent GitHub commit-object inspection of 4239593710f54484e615f7dddce591483a4fe89d maps the preserved author email krishnaverma8839@gmail.com to GitHub login **KrishnaVerma008**. This is commit attribution, distinct from actual Cloud CLI authentication **subhashinitunes0110** and intended connected **krishnaverma2025-byte**. User explicitly authorized retaining existing identity when switching was unavailable. Do not claim those accounts are equivalent, that migration succeeded or that the intended account's email was verified; do not rewrite authors to hide the distinction.


5 December regression additions: check_showcase_browser.py performs the actual four-role both-leg UI closure/reopen/exact-review/assessment/acceptance/completion rehearsal with 72 sanitized responsive captures (`--quick` skips captures only). check_signal_demo_browser.py supports `--scenario matched|route-change|readback-failure` with actual owned recordings, safe transition reasons and earlier-readback/no-restoration checks. The isolated CLI retains both explicit intervention flags for diagnostics; nonmatched scenarios intentionally return exit1 because they are not valid performance comparisons. New diagnostic output must stay in unused temporary paths outside historical research. See V5_DAILY_20261205.md and V5_VISUAL_REPORT_20261205.md.


## Product simplification sprint — 5 December 2026

Exact intended GitHub identity: **krishnaverma2025-byte**. The connected GitHub profile and repository WRITE permission are verified separately from Cloud CLI identity. Prefer that authorized connection for supported GitHub operations. Cloud CLI fallback subhashinitunes0110 remains explicitly authorized if migration is unavailable. Never equate connected identity, commit attribution and CLI authentication. Obtain author email from verified GitHub metadata/an actual attributed legitimate commit; never guess or create an empty attribution commit. Fresh-restoration persistence must be tested before claiming it. Neither automation may be changed.

There is **no fixed three/four milestone limit**. Continue as many useful coherent increments as actual safe execution capacity permits. Inspect code before selecting work; push/verify each increment before starting the next. Run focused tests per increment and an appropriate full matrix before final delivery; do not repeat expensive identical checks without a meaningful change/failure. Keep concise continuous durable checkpoints, skip unchanged external blockers, avoid redundant planning/documentation and reserve enough capacity for verification/publication/handoff. Report the actual stopping reason; never claim allowance exhaustion without evidence or buy resets/credits.

The required default experience is simple, map-first and role/stage specific. Classify every visible control as essential, contextual, advanced operator, developer diagnostic or redundant. Preserve authorized advanced tools, data provenance, safety cleanup/recovery, exact approvals, explicit arrivals, privacy and historical research. Use docs/V5_RELEASE_PLAN.md for measurable acceptance/status and the dependency-aware 15 December planning target, not a completion guarantee. Maintain stable unresolved finding IDs in V5_PROGRESS.md; check actual code before reopening a resolved finding.


Attribution proof: legitimate connected-account release-plan commit d7418e1449d08520e1db2c4cc14f374a6a0de883 is attributed by GitHub to krishnaverma2025-byte (id252337051). Its actual fetched Git author/committer name is krishnaverma2025-byte, email krishna.verma2025@vitstudent.ac.in. Repository-local author was configured from this metadata; do not substitute the older author. This is verified association/attribution, not proof of Cloud CLI identity migration or the account email-settings verification flag. A fresh checkout must independently check its author/auth; restored Cloud persistence remains unverified.
