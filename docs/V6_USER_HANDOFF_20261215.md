**Standing authorization, 18 December 2026.** [Owner instruction](V6_USER_AUTHORIZATION_20261218.md) supersedes all earlier intermediate approval holds below, including the 9 and 15 December scopes. Continue M3, M4 and M5 in sequence with independent verification. Personal testing remains pending. Neither Mac execution nor production readiness is established.

# CITYBRAIN V6 — CLOUD RECOVERY, INDEPENDENT REVIEW FIXES AND M1 DELIVERY

Begin actual engineering work immediately.

Do not repeat the previous daily report without investigating the outstanding independent review findings.

## 1. Current project state

Repository: https://github.com/arghsahai/CityBrain

Development branch:
feature/citybrain-v6-intelligent-emergency-navigation

Environment:
CityBrain-V5-Cloud

Published environmentConfigId:
d538ea5a-3390-4357-9f66-77411ac61baa~asenvcfg_9bdaf4a2280881918eeb04239af35dbf

Repository directory:
/workspace/CityBrain

Latest independently verified remote SHA:
73f133322f007be0483546c970c2d53dd52f93da

Independent review date:
15 December 2026 IST

Latest recorded verification:

- 717 pytest passed.
- One known historical-integrity failure.
- 18 focused V6 tests passed.
- Five existing integrated V6 browser scenarios passed.
- One dedicated session-restart browser regression passed.
- Ten legacy compatibility scripts passed.
- Fresh extracted Linux TEST package passed its actual SUMO journey.

These are previously recorded results, not newly executed tests.

## 2. PRIORITY P0 — Recover the Cloud environment

Today's scheduled execution failed with:

failed to query executor configuration capabilities

No repository access, fetch, tests or implementation occurred during that run.

First determine whether the published Cloud environment can now start successfully.

Verify:

- Correct saved environment configuration.
- Cloud executor availability.
- Repository accessibility.
- GitHub connectivity.
- Existing Python environment.
- SUMO and TraCI availability.
- Browser testing capability.

Use supported recovery and diagnostic mechanisms only.

Do not create a duplicate environment, alter the published configuration without authorization, or fall back to my local computer.

If Cloud remains unavailable, report the exact infrastructure blocker and which supported recovery options are actually available.

Do not misrepresent an infrastructure failure as a CityBrain application defect.

If the Cloud environment is restored, continue immediately with the following implementation tasks.

## 3. Synchronize with the actual repository

Fetch the latest V6 branch.

Inspect and preserve any existing worktree changes.

Read:

- AGENTS.md
- docs/V6_PROGRESS.md
- docs/V6_PRODUCT_VISION.md
- docs/V6_USER_REQUIREMENTS_20261209.md
- docs/V6_ARCHITECTURE.md
- docs/V6_ROADMAP.md
- docs/V6_SESSION_RECOVERY.md
- docs/V6_LOCAL_TEST.md
- docs/V6_M2_PLAN.md

The latest independent review identified two potential frontend defects that have not been imported into the development checkpoint.

Use the following findings as the explicit independent-review handoff.

Check whether either finding has already been resolved in a newer commit before implementing changes.

## 4. PRIORITY P1 — M1-RECOVERY-002

Title:
Map controls may remain active after disposable-session replacement.

Severity:
Medium, requires runtime reproduction.

Affected file:
dashboard/v6/app.js

Relevant symbols:

- replacementSession()
- zoomAt()
- recenter handler
- zoom-in handler
- zoom-out handler
- SVG pointer handlers
- Wheel and keyboard handlers

### Suspected defect

The existing M1-RECOVERY-001 fix correctly detects replacement of a disposable server session.

However, replacementSession() clears state and view, while existing map controls may still access those objects.

For example, zoomAt() may access view.zoom after view has become null.

### Reproduction

1. Start the actual V6 TEST server and owned SUMO instance.
2. Open the citizen and ambulance applications.
3. Establish an active map view.
4. Restart the disposable server while keeping the browser tabs open.
5. Wait for the explicit session-replacement screen.
6. Exercise zoom, recenter, wheel, pointer, touch and keyboard interactions.
7. Inspect actual JavaScript exceptions and state changes.

Also test interactions before initial map state becomes available.

### Required fix if reproduced

- Disable unavailable map controls during initialization and session replacement.
- Guard map operations against missing state or view.
- Cancel stale gesture state.
- Prevent stale handlers from restoring the previous mission or map.
- Preserve explicit Open fresh TEST session recovery.
- Restore normal map interaction after a successful explicit reload.

Extend the existing regression checker:

tools/check_v6_restart_browser.py

Do not create an unnecessary competing browser checker.

### Acceptance

- Zero JavaScript exceptions during replacement-state interactions.
- No stale report or route restored.
- No unintended mutation.
- No automatic replay.
- Explicit reload restores normal map controls.
- Existing map gestures and actual SUMO navigation remain functional.

Preserve M1-RECOVERY-001 and its session-identity safeguards.

## 5. PRIORITY P1 — M1-STATE-001

Title:
Interrupted mutation response parsing may bypass uncertain-write protection.

Severity:
Medium, requires runtime reproduction.

Affected file:
dashboard/v6/app.js

Relevant function:
write(path, body)

### Suspected defect

The existing implementation sets a received flag immediately after fetch() returns, before response.json() successfully completes.

Receiving HTTP headers does not establish that a mutation response was completely and authoritatively decoded.

If the backend commits a report or acceptance but the response body is interrupted, truncated or malformed, the frontend may incorrectly treat the outcome as a known failure.

This can potentially bypass the existing uncertain-write acknowledgment mechanism.

### Reproduction

Test actual backend-committed mutations with:

- Interrupted response body after HTTP headers.
- Truncated JSON.
- Invalid JSON.
- Unexpected response structure.
- Connection interruption during response decoding.

Cover at least:

- Citizen accident-report submission.
- Ambulance mission acceptance.

Distinguish these cases from valid, authoritative server rejections.

Do not claim a duplicate dispatch occurred unless demonstrated.

### Required fix if reproduced

- Distinguish received HTTP headers from a successfully decoded authoritative response.
- Treat unconfirmed mutation outcomes as uncertain.
- Pause subsequent mutations.
- Refresh authoritative backend state.
- Require explicit acknowledgment where applicable.
- Preserve session-identity and version fencing.
- Prevent automatic replay.
- Preserve command idempotency and transactional assignment.

### Acceptance

Verify that:

1. The backend commits an actual report or acceptance.
2. The response body is interrupted or invalid.
3. The frontend recognizes the uncertain outcome.
4. Further writes remain blocked.
5. Authoritative state is refreshed.
6. Explicit acknowledgment is required.
7. No duplicate mission or assignment is created.
8. Normal operation resumes only through the supported recovery flow.

Add focused regression coverage to the existing test architecture.

## 6. Review both findings together

Inspect interactions between:

- Session replacement.
- Delayed mutation responses.
- State-version ordering.
- Browser reconnect.
- Explicit acknowledgment.
- Map initialization.
- In-flight location callbacks.
- User interaction during recovery.

Preserve the existing architecture.

Do not rewrite the coordinator, HTTP service, simulator or complete frontend merely to address these two edge cases.

If a finding does not reproduce, document the evidence rather than implementing speculative changes.

## 7. Improve actual personal testing delivery

The current package is documented as Linux-tested, but actual MacBook testing remains pending.

The user should not need to rely on Cloud preview to evaluate the application.

Preserve and verify:

- Start-CityBrain-V6.command
- tools/start_v6_local.py
- tools/build_v6_test_bundle.py
- tools/check_v6_bundle.py
- requirements-v6.txt

The application must remain straightforward to run on an Apple Silicon MacBook.

If runtime changes are published, generate an updated clean source ZIP from the final verified commit.

Include:

- Complete required V6 source.
- Retained map and SUMO network assets.
- Startup script.
- Dependencies.
- README and testing walkthrough.
- Source commit manifest.
- File hashes.
- Archive checksum.

Exclude credentials, virtual environments, private runtime data and unnecessary research archives.

Verify the exact final ZIP and its runtime-file hashes against the tested source.

Where possible, test the final clean archive itself after extraction, including a path containing spaces.

Do not describe Linux execution as native macOS validation.

Provide the actual downloadable package through a supported artifact mechanism.

## 8. Cloud preview issue

The previous reported preview output was 480.

Do not claim its cause is established.

Investigate private interactive access only if the environment now offers a genuinely changed supported capability.

Do not repeatedly retry the same failed shared-browser mechanism.

If the Cloud Desktop viewer is supported, verify the actual application inside the Cloud browser.

Confirm that the user can interact with it before claiming successful preview delivery.

Keep the authentication-free TEST application bound to localhost.

Do not:

- Bind publicly.
- Disable Host/Origin safeguards.
- Create insecure forwarding proxies.
- Invent unsupported Codex tunnel commands.
- Guarantee Cloud process persistence after the task ends.

If the preview remains unavailable, prioritize the verified downloadable local TEST package.

## 9. Actual integrated acceptance

After meaningful runtime fixes, execute the actual first-milestone workflow:

Citizen selects incident location
→ Reports accident
→ Automatic ambulance notification
→ Driver accepts
→ Actual route appears
→ SUMO ambulance moves
→ Both applications observe shared position
→ Actual incident arrival is detected
→ Crew confirms arrival.

Verify that the frontend remains simple and map-first.

Do not introduce login screens, route approval forms, coordinates, road IDs, raw JSON or unnecessary technical options.

Inspect actual rendered mobile and desktop screens where the changes are relevant.

## 10. Regression requirements

Run meaningful checks appropriate to the changes, including:

- Focused V6 pytest.
- Existing integrated V6 browser scenarios.
- Replacement-session regression.
- Interrupted-response regression.
- Actual SUMO movement and arrival.
- Duplicate mutation protection.
- Reconnect behavior.
- Local startup.
- Source-package integrity.

Run appropriate full regression and legacy checks before publishing a changed runtime release.

Preserve the historical baseline:

2,172 expected files.
24 retained.
2,148 missing.

Never hide, skip, xfail or weaken the historical-integrity failure.

Record exact commands, actual outcomes and tested source revisions.

Do not claim old results as new execution.

## 11. Update the shared review checkpoint

Update docs/V6_PROGRESS.md with stable findings:

- M1-RECOVERY-001
- M1-RECOVERY-002
- M1-STATE-001
- M1-ACCESS-001
- M1-START-001
- M1-APPROVAL-001
- M1-UX-001

For each relevant finding record:

- Current status.
- Actual reproduction.
- Root cause, if established.
- Implemented correction.
- Tests and evidence.
- Commit reference.
- Remaining action.

This is necessary so the independent 12:30 PM reviewer and next 6:30 AM developer can track the same work.

Do not assume findings in the separate reviewer chat are automatically available to development.

## 12. M2 preparation and approval gate

The next major milestone remains:

M2 — Injury assessment and intelligent hospital matching.

Preserve the existing bounded implementation plan in docs/V6_M2_PLAN.md.

Do not repeat its design unnecessarily.

M2 will introduce:

- Arrival-triggered injury assessment.
- Natural-language observations.
- Quick-reply injury selections.
- Multiple anonymous TEST patients.
- Negation and uncertainty handling.
- Crew-confirmed resource requirements.
- Three or more distinct fictional hospital profiles.
- Capability and capacity filtering.
- Traffic-aware hospital ranking.
- Explainable recommendation.

Do not implement M2 unless I explicitly authorize it.

Do not interpret this recovery prompt or passing tests as approval.

Do not implement M3 reservations, second-leg transport, M4 predictive green corridor or M5 research experiments prematurely.

## 13. Git governance

Work exclusively in the published Cloud environment.

Publish verified changes only to:

feature/citybrain-v6-intelligent-emergency-navigation

For each genuine verified increment:

1. Reproduce.
2. Implement.
3. Test.
4. Review the diff.
5. Update the progress checkpoint.
6. Commit.
7. Push.
8. Independently verify remote SHA.

Preserve all V5 and main branch history, teammate contributions and original research.

Do not force-push, merge, overwrite existing work or create unnecessary PRs.

Keep both existing automations unchanged.

Preserve the verified contribution identity krishnaverma2025-byte.

## 14. Safety boundaries

No real emergency dispatch.

No genuine HERE traffic requests.

No unauthorized paid APIs.

No credit purchases.

No clinical diagnosis or treatment prescription.

No real patient-identifying data.

No physical traffic-signal control.

No public authentication-free deployment.

No historical research regeneration or evidence suppression.

## 15. Final delivery

Provide:

1. Cloud recovery result.
2. Starting and ending remote SHA.
3. M1-RECOVERY-002 reproduction and resolution.
4. M1-STATE-001 reproduction and resolution.
5. Actual fixes and commit links.
6. Tests actually executed.
7. Current application screenshots where relevant.
8. Updated downloadable TEST source package if changed.
9. Package checksum and tested revision.
10. Simplified MacBook startup procedure.
11. Actual private-preview status.
12. Updated stable-finding tracker.
13. Remaining blockers.
14. Exact next checkpoint.

If both findings have already been fixed, verify their current evidence and avoid duplicate work.

If Cloud remains unavailable, report the demonstrated infrastructure failure without local fallback.

If no additional authorized work remains after resolving the findings, stop at the M1 personal-evaluation gate.

Begin Cloud recovery and actual defect reproduction immediately.

## Explicit authorization exception — 15 December 2026 IST

User's accompanying instruction supersedes the earlier M2 gate in this handoff:

> After reproducing and resolving the outstanding M1 recovery findings, I explicitly authorize implementation of the bounded M2 plan in docs/V6_M2_PLAN.md, even though personal M1 testing remains pending. Record this as an authorization exception, not as proof of personal acceptance.
> Implement arrival-triggered injury assessment, natural-language observation processing, crew-confirmed requirements and intelligent fictional hospital matching.
> Keep M1 personal testing open. Complete and verify M2 before proceeding to subsequent milestones. Preserve all existing safety and research constraints.

M3–M5 remain unauthorized. Personal M1 acceptance is not established.
