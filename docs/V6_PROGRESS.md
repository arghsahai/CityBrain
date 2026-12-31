# V6 active checkpoint · 31 December 2026

**Standing authorization, 18 December 2026.** [Owner instruction](V6_USER_AUTHORIZATION_20261218.md) supersedes all earlier intermediate approval holds below, including the 9 and 15 December scopes. Continue from the earliest unfinished M1–M5 requirement with independent verification. Personal testing remains pending. Neither Mac execution nor production readiness is established.

## Release checkpoint · 31 December 2026

Started at 4d06f185820624f6ea0e4ce1ae36bc5b24463b7a. Verified [refused streams](https://github.com/arghsahai/CityBrain/commit/adeb28eba83de6e328bcdd73dc4e97bd9b5ec95d), [stalled dispatch](https://github.com/arghsahai/CityBrain/commit/2f837d5a2860cc4fa0cbe10f58b962210da494ed) and [incomplete events](https://github.com/arghsahai/CityBrain/commit/78ec815c401a9f6ba0ca8c12b4aa61269151bd5b) independently with ls-remote and fetch. Tested runtime 78ec815c401a9f6ba0ca8c12b4aa61269151bd5b. The subsequent delivery update contains documentation and verification records only.

[Delivery and screenshots](V6_DELIVERY.md) · [Package record](v6-release-20261231/verification.json). CityBrain-V6-TEST-78ec815.zip SHA-256 `0f00b060a6d0a807c02799adc51292059c3cf7cefc458c97cce9be6c2c8d8af8`. All 112 files matched Git. A [clean Linux installation](v6-release-20261231/package.json) completed the two legs, handover and shutdown. Inspected all four workspaces. [26 Chromium runs](v6-release-20261231/browser-exits.txt) and [ten legacy scripts](v6-release-20261231/legacy.txt) passed. [Full pytest](v6-release-20261231/pytest.txt) returned 822 passed and one historical integrity failure. [Separate inventory](v6-release-20261231/integrity.json) confirmed 2,172 expected, 24 present and 2,148 missing with no other differences. CI unverified.

**Next checkpoint.** Inspect any fresh review findings and capture arrival-timeout.json on recurrence of M3-QA-001. The concurrent [four-role run](v6-release-20261231/transport.json) passed this time. The [intentional acknowledgment gate](v6-release-20261231/expected-gate.json) kept arrival disabled correctly. Neither observation explains the earlier timeout. Keep 7732945699 observe-only pending independent joint-stop and pedestrian clearance review. Keep M5 queue eligibility unchanged pending independent demand and a reviewed objective for ambulance delay versus background delay. Native Apple Silicon and personal testing remain open. Only SSH was advertised. No evidence established the cause of preview 480.

## M1-RECOVERY-007 · 31 December · Incomplete event frames

From verified 2f837d5a2860cc4fa0cbe10f58b962210da494ed. [An injected incomplete frame](v6-stream-20261231/frame-before.json) without an identity triggered a [false restart](v6-stream-20261231/identity-before.png). A frame with a high version and no fleet advanced the displayed [clock to 100 s](v6-stream-20261231/version-before.png) and rejected the real 0.5 s update.

dashboard/v6/app.js checks snapshot identity, clock, version, simulator status, core collections and workspace selection on both GET and event data. [The new Chromium regression](v6-stream-20261231/frame-after.json) in tools/check_v6_frame_browser.py verified [paused controls and retained pin](v6-stream-20261231/identity-after.png), [recovery](v6-stream-20261231/version-resumed.png) on the next valid event and zero posts. Genuine replacement and all four startup recovery checks passed. Next verify the clean release, including actual dispatch and handover.

## M1-RECOVERY-006 · 31 December · Pause on silent subscriptions

From verified adeb28eba83de6e328bcdd73dc4e97bd9b5ec95d. A test server sent one actual snapshot and held the socket open. SUMO reassigned the incident to Ambulance 2 at expiry. [Before](v6-stream-20261231/silence-before.json), the first crew still saw [the old offer and a live connection](v6-stream-20261231/silence-before.png). No acceptance was sent.

dashboard/v6/app.js pauses actions after eight seconds without a current event, closes the stalled stream and waits for fresh live state. dashboard/v6/style.css marks the connection amber. [The regression](v6-stream-20261231/silence-final.json) in tools/check_v6_silence_browser.py used the loopback server fixture in tools/check_v6_browser.py. It verified [no stale action or route](v6-stream-20261231/silence-final.png), [the correct replacement offer with nine seconds left](v6-stream-20261231/reassigned.png) and no automatic writes. The refusal case also passed again. Next verify incomplete event data cannot be mistaken for a genuine server restart.

## M1-RECOVERY-005 · 31 December · Reopen refused streams

Clean Cloud head 4d06f185820624f6ea0e4ce1ae36bc5b24463b7a. No fresh repository review comments or M3-QA-001 timeout artifacts found. A single simulated HTTP 503 on each initial event subscription left [all four tabs disconnected](v6-stream-20261231/subscription-before.json). Chromium made no further attempt. The [crew missed an offer](v6-stream-20261231/crew-before.png).

dashboard/v6/app.js now reopens a closed subscription after one second, backing off to 15 seconds on repeated refusal. Existing native reconnects remain in charge while connecting. Switching roles, going offline, page exit and replacement invalidate the old subscription. [The new Chromium check](v6-stream-20261231/subscription-after.json) in tools/check_v6_subscription_browser.py saw four second attempts, a retained [citizen pin](v6-stream-20261231/citizen-after.png), [live crew offer](v6-stream-20261231/crew-after.png), [hospital](v6-stream-20261231/hospital-after.png) and [Monitor](v6-stream-20261231/control-after.png) at the same SUMO clock, with zero browser writes. The restart workflow passed. Next test silent streams. These tests do not establish the cause of M3-QA-001.

## Release checkpoint · 30 December 2026

Clean Cloud start 89d5db41bc628550537a64d1e707a2bbfdd4ed68. Each push verified independently by ls-remote and fetch. [Crew switch](https://github.com/arghsahai/CityBrain/commit/fd265fcb1d0bef024db81eb006fc59b37a6a452e), [live assessment](https://github.com/arghsahai/CityBrain/commit/187c3b3d6c3ce3f72d1488cc635295c6c2f1c00c), [dropped proposal](https://github.com/arghsahai/CityBrain/commit/21f419307500f8139c016c382905a288c18652cd) and [review after cancellation](https://github.com/arghsahai/CityBrain/commit/5ff7c00cb804cb8c385981fbafe6fa3040581b0f) bring the runtime to 5ff7c00cb804cb8c385981fbafe6fa3040581b0f. [Diagnostic 4673fe5](https://github.com/arghsahai/CityBrain/commit/4673fe567e77824cbd5221374e7f8f1b1fda4b26) changes verification only.

[Delivery and screenshots](V6_DELIVERY.md) · [Package record](v6-release-20261230/verification.json). CityBrain-V6-TEST-5ff7c00.zip SHA-256 `a09c7bd2618aa2835979550d857da662f18780a4abe701cb70ca38ce1e63def1`. 112 packaged files matched Git and [fresh Cloud Linux installation](v6-release-20261230/package.json) completed both legs, handover and shutdown. Four workspaces inspected. [Initial browser matrix](v6-release-20261230/browser-exits.txt) passed 23 runs. [Early cases repeated at the final runtime](v6-release-20261230/early-replay.txt) passed eight of nine. M3-QA-001 remains open despite successful repeats below. [57 focused checks](v6-release-20261230/focused.txt) passed at the final runtime. The full suite and initial browser matrix started before the final JS cancellation change. [Full pytest](v6-release-20261230/pytest.txt) returned 822 passed and one historical failure. [Separate integrity check](v6-release-20261230/integrity.json) confirmed 2,172 expected, 24 present, 2,148 missing and no additional differences. [All ten legacy checks](v6-release-20261230/legacy.txt) passed. CI unverified.

**Next checkpoint.** Review any fresh findings and M3-QA-001 traces before changing runtime behavior. No evidence supports weakening the arrival gate. Independent joint-stop and pedestrian clearance review is still required before any second priority writer. Keep 7732945699 observe-only. M5 requires independent demand and a reviewed ambulance versus background delay objective before changing queue eligibility. Native Apple Silicon and personal evaluation remain open. Only SSH was advertised, with no new evidence on preview 480.

## M3-QA-001 · 30 December · Open intermittent arrival timeout

At verified runtime 5ff7c00cb804cb8c385981fbafe6fa3040581b0f a concurrent repeat timed out with disabled incident confirmation. An instrumented replay and the original script on its own passed. The cause remains unknown. tools/check_v6_transport_browser.py now records simulator time and arrival source, connection, UI clock, acknowledgment and action status on timeout. It rethrows the failure. No private observation text or request bodies are captured.

[The browser regression](v6-crew-20261230/qa-journey.json) in tools/check_v6_browser.py used an intentional lost acceptance reply to [verify diagnostic capture](v6-crew-20261230/expected-gate.json). Arrival correctly stayed gated until manual acknowledgment. This controlled case does not explain the original timeout. [The updated four-role check](v6-crew-20261230/qa-transport.json) passed without changing the 90-second timeout. Next publish the complete verification record and inspect arrival-timeout.json if the failure recurs.

## M3-CREW-002 · 30 December · Fresh review after cancellation

From verified 21f419307500f8139c016c382905a288c18652cd. After a second hold in the same tab, [cancellation](v6-crew-20261230/cancel-before.json) reported [a nonexistent peer edit](v6-crew-20261230/cancel-before.png). dashboard/v6/assessment.js retires the pending confirmation on its transition to a requested hold. A cancellation opens [a fresh requirements review](v6-crew-20261230/cancel-after.png).

[The extended switch check](v6-crew-20261230/cancel-after.json) in tools/check_v6_switch_browser.py verified both releases, no false conflict and disabled submission until fresh crew acknowledgment. The focused draft workflow also passed. Next verify the clean package, full suite and four-role journeys.

## M2-STATE-003 · 30 December · Dropped retained proposals

From verified 187c3b3d6c3ce3f72d1488cc635295c6c2f1c00c. Chromium [dropped the retained proposal](v6-crew-20261230/drop-before.json) before server receipt. The busy redraw discarded local observations and [showed the peer review](v6-crew-20261230/drop-before.png). dashboard/v6/assessment.js tracks the submitted action and revision. A proposal now needs matching observations in the next server review to replace the pending draft.

The extended tools/check_v6_draft_browser.py [confirmed](v6-crew-20261230/drop-after.json) exactly one dropped attempt, no server change, no automatic replay and [retained text after acknowledgment](v6-crew-20261230/drop-after.png). The multi-patient M2 workflow passed through advisory matching, redaction and edit invalidation. Next check the return to review after cancelling a hold.

## M2-STATE-002 · 30 December · Live assessment changes

From verified fd265fcb1d0bef024db81eb006fc59b37a6a452e. [Before](v6-crew-20261230/draft-original.json), typing hid a [peer update](v6-crew-20261230/conflict-original.png) and a second focused tab [still showed observations during the hospital trip](v6-crew-20261230/navigation-original.png). A repeated proposal with unchanged text left the conflict handler sending revision 1 instead of 2, which the coordinator correctly rejected with HTTP 400.

dashboard/v6/app.js now preserves focus only while the same draft remains writable. An assessment revision is part of the event binding even if visible content is unchanged. [The new Chromium check](v6-crew-20261230/draft-after.json) in tools/check_v6_draft_browser.py verified uninterrupted typing on a clock tick, a [retained draft](v6-crew-20261230/conflict-after.png), one explicit proposal at revision 2, crew review, a hold and [verified second-leg navigation](v6-crew-20261230/navigation-after.png). The existing M2 journey passed. Next check a dropped proposal during conflict recovery.

## M3-CREW-001 · 30 December · Switching to a held transport

Clean Cloud head 89d5db41bc628550537a64d1e707a2bbfdd4ed68. No new repository review comments found. After SUMO arrival, crew confirmation and a hospital request, switching away and back to Ambulance 1 [threw a missing-name error](v6-crew-20261230/switch-before.json) before starting a fresh read. The crew saw [false availability](v6-crew-20261230/switch-before.png). The previous snapshot legitimately omitted transport details.

dashboard/v6/app.js now clears missions on crew switch, retains the session fence and roster, and shows [a pending read](v6-crew-20261230/switch-after.png) until the selected crew receives its scoped snapshot. [Chromium regression](v6-crew-20261230/switch-after.json) in tools/check_v6_switch_browser.py verified no early action, [the restored hold](v6-crew-20261230/restored.png), continued clock updates and one explicit cancellation releasing capacity. Offer focus and idle map checks passed for both ambulances. Next investigate concurrent assessment changes during typing and verify the release.

## Release checkpoint · 29 December 2026

Started clean at 9688d9bb47a1463e71bdac9cb1759aca17ca4056. Verified each push by ls-remote and fetch. [Facility switch](https://github.com/arghsahai/CityBrain/commit/9e350e7450974d8161f44ac8e521b9193faf0767), [inventory recovery](https://github.com/arghsahai/CityBrain/commit/f6c96529419b18e795da0806ca3a810c557d47ac) and [intake status](https://github.com/arghsahai/CityBrain/commit/c7d80b27becf000f126ff08ad40c1d304bdbd407) bring the tested runtime to c7d80b27becf000f126ff08ad40c1d304bdbd407. Only app.js and hospital.js changed in the package.

[Delivery and reproduction](V6_DELIVERY.md) · [Verified package](v6-release-20261229/verification.json). CityBrain-V6-TEST-c7d80b2.zip SHA-256 `4f16fa4c38c7253844040732df49af89fdb4141dc9fe2264ffb1740caf59ceb7`. All 112 packaged files matched Git. A [fresh Linux installation](v6-release-20261229/package.json) completed both SUMO legs, handover and clean shutdown. Inspected all four roles. [20 Chromium scripts](v6-release-20261229/browser-exits.txt) passed across 21 runs. All [ten legacy scripts](v6-release-20261229/legacy.txt) passed. [Pytest](v6-release-20261229/pytest.txt) returned 822 passed and one historical failure. [Separate integrity check](v6-release-20261229/integrity.json) confirmed 2,172 expected, 24 present, 2,148 missing and no other discrepancies. CI unverified.

**Next checkpoint.** Review any new owner or reviewer findings. M4-COVERAGE-001 still needs independent review of [joint stop and pedestrian clearance](V6_SIGNAL_REVIEW.md) before a second writer. Keep 7732945699 observe-only. M5 needs independent demand and a reviewed objective weighing ambulance and background delay before changing eligibility. No additional queue study or timing change this run. M1-START-001 native Apple Silicon and personal testing remain open. M1-ACCESS-001 remains unresolved. The available service was SSH only and the cause of HTTP 480 remains unknown.

## M3-INTAKE-001 · 29 December · Accurate hospital readiness

From verified f6c96529419b18e795da0806ca3a810c557d47ac. [Before](v6-hospital-20261229/intake-before.json), the idle heading promised readiness in all eight cases, including [expired](v6-hospital-20261229/expired-before.png) reports and [stopped](v6-hospital-20261229/stopped-before.png) simulation. The hospital now explains disconnection, [paused intake](v6-hospital-20261229/paused-after.png), zero free beds, [nonfunctional beds](v6-hospital-20261229/unavailable-after.png), [expiry](v6-hospital-20261229/expired-after.png) and [terminal failure](v6-hospital-20261229/stopped-after.png). The normal and renewed states still show readiness.

[All eight checks](v6-hospital-20261229/intake-after.json) passed in tools/check_v6_intake_browser.py with disposable loopback Chromium, a shortened fixture expiry, actual SUMO step and injected stop. One-bed eligibility is checked separately from connection and simulator status. Mission-specific routing, allocation and handover remain server decisions. Next verify the full suite and clean extracted package.

## M3-REV-002 · 29 December · Resource revision and offline drafts

From verified 9e350e7450974d8161f44ac8e521b9193faf0767. In Chromium [before the fix](v6-hospital-20261229/inventory-before.json), disconnecting closed the inventory editor, reopening it offline left [all ten quantities blank](v6-hospital-20261229/reconnected-before.png) on reconnect, and a second tab publishing identical values at the same time left the first tab at revision 0. No incorrect submission was necessary to reproduce this.

dashboard/v6/app.js keeps the open draft in memory across disabled states, only for the same inventory revision. A change invalidates the editor even when all visible quantities and times match. [After](v6-hospital-20261229/inventory-after.json), tools/check_v6_inventory_browser.py verified [the saved screen inputs](v6-hospital-20261229/reconnected-after.png), [revision warning](v6-hospital-20261229/peer-update-after.png), a fresh review and two explicit publications at revisions 0 and 1. No automatic write. Next check the idle readiness message against paused, expired and unavailable inventory.

## M3-SCOPE-001 · 29 December · Hospital switch isolation

Cloud execution recovered at clean 9688d9bb47a1463e71bdac9cb1759aca17ca4056. No new issue or commit comments found. With an incoming TEST request at Trauma B, delaying the Community A read left [the first ambulance visible](v6-hospital-20261229/scope-before.png) and prematurely announced readiness. dashboard/v6/app.js now removes scoped data and shows [a waiting state](v6-hospital-20261229/scope-after.png) until the selected facility snapshot arrives. The session fence remains active.

tools/check_v6_facility_browser.py used an owned SUMO arrival and a delayed HTTP read in Chromium. [Before](v6-hospital-20261229/scope-before.json) and [after](v6-hospital-20261229/scope-after.json) cover zoom and recenter during the switch, no previous marker, summary or decision on the fixed screen, and exactly one acceptance on explicit return. Next verify disconnected resource editing and concurrent reports.

## Release checkpoint · 27 December 2026

Clean start 425a7a045d6e3852f2dc6a0485340a1f25811236. Independently fetched [map fix 4dc391b](https://github.com/arghsahai/CityBrain/commit/4dc391b5b140417fd0654f527de8eed80c3e606b), [location fix and runtime db563c0](https://github.com/arghsahai/CityBrain/commit/db563c066f108887e9f89579e4f8730cf265438b) and [transport regression 045b685](https://github.com/arghsahai/CityBrain/commit/045b685b9624d2dd75716069efe8cefe02d432a8). No later runtime changes.

[Delivery, reproduction and screenshots](V6_DELIVERY.md) · [Package verification](v6-release-20261227/verification.json). CityBrain-V6-TEST-db563c0.zip SHA-256 `1c09c9fe7894c89cf509dbe47cf1216dd7a72eed92993cf5a8008c88df3d01e6`. Confirmed 112 files against Git. [Clean Linux installation](v6-release-20261227/package.json) completed both legs, handover and shutdown. Inspected the four workspaces. [17 browser scripts](v6-release-20261227/browser-exits.txt) passed across 18 invocations. [Full pytest](v6-release-20261227/pytest.txt) returned 822 passed and one historical failure. [Separate integrity check](v6-release-20261227/integrity.json) recorded 2,172 expected, 24 present, 2,148 missing, no other differences. All [ten legacy checks](v6-release-20261227/legacy.txt) passed. CI unverified.

**Next checkpoint.** Seek independent review of the [joint stop criteria](V6_SIGNAL_REVIEW.md) and pedestrian clearance evidence before expanding beyond one writer. Keep 7732945699 observe-only. Independent demand and an agreed ambulance versus background delay objective remain prerequisites for changing queue policy. Actual Apple Silicon, private HTTP preview and personal testing remain open. The current machine advertised SSH only. The earlier 480 cause is unknown.

## M3-MAP-001 · 27 December · Landscape hospital and Monitor verification

With the 425a7a0 frontend, reaching the acceptance action scrolled [the page](v6-mobile-20261227/hospital-568-original.png) beyond the header. At 568 × 320 the map and page were [620 px tall](v6-mobile-20261227/transport-before.txt) and controls were obscured. Added coverage in tools/check_v6_transport_browser.py against the shared M1-MAP-004 fix. [Hospital](v6-mobile-20261227/hospital-568.png) and [Monitor](v6-mobile-20261227/control-568.png) now fit 568 × 320 and 844 × 390 with all seven navigation and map controls reachable. Only the task sheet needs scrolling. The [four-role run](v6-mobile-20261227/transport.json) checked the request remained pending before explicit acceptance, simulated a damaged acceptance reply, measured actual hospital arrival and completed handover. No further runtime changes. Release results are linked above.

## M1-LOCATION-001 · 27 December · Out-of-area device position

From independently fetched 4dc391b5b140417fd0654f527de8eed80c3e606b. An explicitly consented synthetic location outside the pilot [previously opened a blank map with an enabled confirmation](v6-mobile-20261227/outside-before.png). dashboard/v6/app.js now checks the device position against retained bounds in the browser, [keeps the pilot visible](v6-mobile-20261227/outside-after.png) and waits for an explicit tap or [suggested location choice](v6-mobile-20261227/suggested.png). No substituted report or real device data.

[Focused Chromium check](v6-mobile-20261227/location-after.json) in tools/check_v6_location_browser.py passed including declined consent, no initial POST and a late callback after a newer choice. All five workflows in tools/check_v6_browser.py passed including an independent HTTP 400 for an unsupported report and a successful retry with a supported simulated device location. Ten legacy scripts passed. Standalone historical validation still fails with 2,148 missing. Package and suite results are linked above.

## M1-MAP-004 · 27 December · Short-screen pin and route alignment

Clean start 425a7a045d6e3852f2dc6a0485340a1f25811236. No new issues or comments found in the repository since the last run. [Before](v6-mobile-20261227/original.json), the minimum map height shifted the rendered pin 150 CSS pixels below a tap at 568 × 320. The [ambulance was clipped](v6-mobile-20261227/crew-844-original.png) at 844 × 390 and the sheet covered zoom controls on short phones. dashboard/v6/style.css now uses the dynamic viewport and a scrollable side sheet in compact landscape. dashboard/v6/app.js fits the route to measured space between controls.

[After](v6-mobile-20261227/checked.json), tools/check_v6_compact_browser.py passed at nine sizes in Chromium with touch emulation and an actual owned SUMO journey. All sampled taps aligned, the selected vehicle stayed visible with road and route offsets below one CSS pixel, and no map button or workspace link was covered at the tested centers. [Repaired crew view](v6-mobile-20261227/crew-844-checked.png) · [Dark landscape](v6-mobile-20261227/crew-667-checked.png). Before replay used the original 425a7a0 JS and CSS served over the same loopback fixture. See M1-LOCATION-001 above for device recovery.

## Release checkpoint · 26 December 2026

Clean start 16596b1bed17b507d5f86a51280b9273bb812634. Published and independently fetched [crew fix 0fa71ff](https://github.com/arghsahai/CityBrain/commit/0fa71ffe23df5dd9dfc2c551d38e2b098bd1e53e), [citizen fix and packaged runtime c6bba89](https://github.com/arghsahai/CityBrain/commit/c6bba89cd8ffd529d7a513ce3b43184192a8d725) and [signal tests e047e8f](https://github.com/arghsahai/CityBrain/commit/e047e8f7ea18c0808e08ac831166c1c07eabc413). No subsequent application edits.

[Delivery guide and screenshots](V6_DELIVERY.md) · [ZIP verification](v6-release-20261226/verification.json). The 112 files in CityBrain-V6-TEST-c6bba89.zip match the runtime. SHA-256 `82c0800f86ed39468c511a00d3f440d434a13f5dc43bbd9a424c738375aadd0d`. [Fresh Linux installation](v6-release-20261226/package.json) completed both legs and handover at ×1 with clean shutdown. All [15 Chromium scripts](v6-release-20261226/browser-exits.txt) passed including both corridor modes. Four streams showed zero disconnect notices in 36 s. Inspected all four roles. [Full pytest](v6-release-20261226/pytest.txt) returned 814 passed and one historical-integrity failure. [Separate validation](v6-release-20261226/integrity.json) confirmed the known 2,172 expected, 24 present, 2,148 missing and zero other discrepancies. Eight later signal tests and ten legacy scripts passed separately. CI unverified.

**Next checkpoint.** Independently review the joint failure criteria in [M4-FAIL-005](V6_SIGNAL_REVIEW.md) and supply pedestrian clearance evidence before considering a second writer. Keep 7732945699 observe-only. M5 queue policy still needs independent demand and an agreed ambulance versus background delay objective. No new timing or benefit claims. Personal and native Mac testing remain open. This Cloud instance offered no private HTTP preview. The cause of the reported 480 remains unknown.

## M4-FAIL-005 · 26 December · Interrupted individual writes

[Runtime c6bba89cd8ffd529d7a513ce3b43184192a8d725](https://github.com/arghsahai/CityBrain/commit/c6bba89cd8ffd529d7a513ce3b43184192a8d725) published and fetched. [Eight new owned SUMO cases](v6-recovery-20261226/interrupted.txt) in tests/v6/test_v6_corridor.py passed separately from the full suite already underway. The shared clock froze after each lost command reply. At 124 s identical indications masked three distinct next switches. No unverified restoration was published. The [signal review](V6_SIGNAL_REVIEW.md) records a proposed joint recovery boundary. One writer only, no controller changes. Package and browser results are linked above. A second writer still requires independent review and pedestrian clearance evidence.

## M1-RECOVERY-004 · 26 December · Citizen submission identity

From independently verified 0fa71ffe23df5dd9dfc2c551d38e2b098bd1e53e. [Before](v6-recovery-20261226/report-before.json), Chromium aborted the POST before delivery and the citizen still saw [another report's timeline](v6-recovery-20261226/dropped-before.png) based on location and age. The change-location button also remained active during the write.

citybrain/v6/coordinator.py and server.py now resolve the exact command, including accepted duplicates. dashboard/v6/app.js correlates responses and protects the pending pin. [After](v6-recovery-20261226/report-after.json), [a dropped report stays unconfirmed](v6-recovery-20261226/dropped-after.png) while [a registered duplicate recovers](v6-recovery-20261226/alias-after.png). tools/check_v6_report_browser.py passed all four cases including a mismatched reply, delayed read behind the live clock, acknowledgment, no replay and one explicit retry with the same key. All eight tests in tests/v6/test_server.py and [eight damaged-response cases](v6-recovery-20261226/damaged-responses.json) passed. Legacy scripts passed. Historical integrity remains at 2,148 missing. The combined runtime and clean installation are covered above.

## M1-FOCUS-002 · 26 December · Live crew offers

Clean start 16596b1bed17b507d5f86a51280b9273bb812634. [Before](v6-recovery-20261226/offer-before.json), a focused ambulance selector or cancelled touch prevented the offer from appearing. Switching with ArrowDown left [previous crew actions](v6-recovery-20261226/switch-before.png) visible. In dashboard/v6/app.js track panel presses by pointer, release on cancellation or loss of focus and allow live updates while retaining selector focus. [After](v6-recovery-20261226/offer-after.json), [the stale actions disappear](v6-recovery-20261226/switch-after.png). tools/check_v6_offer_browser.py passed in loopback Chromium with owned SUMO at 390, 430 and 1440 px, including a synthetic touch cancellation, timeout, reassignment and acceptance by keyboard after countdown updates. Idle crew map check passed. Same-pin recovery is covered by M1-RECOVERY-004.

## Release checkpoint · 25 December 2026

The published Cloud executor recovered. Clean start ea23d84a1bcf5d9aaaf506e35bc18dde1d918d0f. Published and independently verified [runtime 792b94bcd91c65454e27714d36f294faedc470bf](https://github.com/arghsahai/CityBrain/commit/792b94bcd91c65454e27714d36f294faedc470bf), cb9128f (signal slots and pedestrian scope), 26ec3d5 (six replays) and 8ebca08 (persistent exit blockage). No later runtime changes.

[Delivery guide](V6_DELIVERY.md) · [ZIP verification](v6-release-20261225/verification.json). CityBrain-V6-TEST-792b94b.zip has SHA-256 `6504081100c80ba63b983205421310c13970ab5751967abdb6061d2a75ae5de7`. The clean Linux installation completed both legs and handover with no page errors and clean shutdown. Normal and interrupted corridor browser checks passed. [Full pytest](v6-release-20261225/pytest.txt) returned 803 passed and one failure. All [ten later tests](v6-release-20261225/later-tests.txt) and [ten legacy scripts](v6-release-20261225/legacy.txt) passed separately. [Historical integrity](v6-release-20261225/integrity.json) remains the only failure, 2,172 expected, 24 present, 2,148 missing, no extras or hash or size changes. CI unverified.

**Next checkpoint.** Preserve the one-junction control boundary. Before any second intervention, review a joint recovery contract for loss of either controller during clearance, grant or restoration and establish pedestrian clearance requirements independently of this vehicle-only simulation. The two unused slots are now explained. Queue policy changes still require independent demand and an explicit trade-off objective. Native Apple Silicon launch, personal evaluation and private HTTP access remain open. This instance advertises only SSH. The earlier preview 480 cause is unknown.

## M4-CLEAR-002 · 25 December · Persistent partial occupancy verified

At 26ec3d5 an owned SUMO crossing probe stopped 2 m into its exit with 3 m still inside. Despite zero internal vehicle counts, all-red held through the 12 s deadline and the worker froze without a grant, passage or restoration. The accepted reservation remained intact. [Focused result](v6-clearance-20261225/hold.txt) and [procedure](V6_SIGNAL_REVIEW.md). No further runtime edits. Package results are linked above.

## M4-COVERAGE-004 · 25 December · Unused slots explained

At 792b94b, removing one residential approach from a disposable topology reproduced both unused slots and the ordinary phase program. [Signal review](V6_SIGNAL_REVIEW.md) and [observations](v6-clearance-20261225/slots.json). Both junctions permit the pedestrian class. Two additional owned simulations stopped on unexpected pedestrian presence before grant or restoration. [All three checks passed](v6-clearance-20261225/scope.txt). No change to runtime, network files or signal authority. The second junction still needs an independently reviewed clearance and joint recovery design.

## M5-CLEAR-001 · 25 December · Six integrated scenarios rechecked

After the 792b94b change, six new owned SUMO runs matched the original measured trips, background loss and signal events. Six record comparisons passed separately. Only the normal and moderate runs exited under protected green. Heavy traffic exited during yellow and all three queue cases exited after restoration. [Raw results](v6-clearance-20261225/replay/) and [interpretation](V6_EVALUATION.md). Keep current timings and eligibility. Independent demand and a reviewed objective are still needed.

## M4-CLEAR-001 · 25 December · Premature grant and restoration fixed

Starting from clean ea23d84, [two failing probes](v6-clearance-20261225/reproduction.txt) showed that a zero internal vehicle count can coexist with partial occupancy at both transitions. The V6 controller now checks the occupancy as well. [Read-back and reproduction](V6_SIGNAL_REVIEW.md) distinguish front passage at 38 s from verified restoration at 41.5 s. The grant remained ten seconds. The second junction remains observe-only.

[27 focused tests](v6-clearance-20261225/focused.txt) and both normal and interrupted Chromium priority journeys passed. Ten legacy scripts exited zero. Historical integrity failed with the known 2,148 missing files and no other discrepancies. See the release checkpoint above for the full run and clean package results.

## Release checkpoint · 23 December 2026

Started on clean fc1360a342721aa73a4d5e03e59510a3403b7a43. Published and verified 7406b0f (bounded state read), ebb0ebf (recoverable startup), [4457e058a34042cdcb26305b96e5f0523b4be78b](https://github.com/arghsahai/CityBrain/commit/4457e058a34042cdcb26305b96e5f0523b4be78b) (crew map and packaged runtime), 4eda184 (ordinary phase boundary) and 2d414f3 (entry wait accounting). Research and delivery commits leave package files unchanged.

[Delivery guide](V6_DELIVERY.md) · [ZIP verification](v6-release-20261223/verification.json). CityBrain-V6-TEST-4457e05.zip has SHA-256 `95a12e3ff3f1f60b7d9380305471445c3af4439724ee0c0b077aab85028cd211`. Fresh Linux installation completed both SUMO legs and handover, then stopped cleanly. All 13 Chromium scripts and ten legacy scripts passed. [Final pytest](v6-release-20261223/pytest.txt) ran the expanded tree including both research increments. 801 passed, one failed in 539.04 s. [Historical integrity](v6-release-20261223/integrity.json) alone failed with 2,172 expected, 24 present and 2,148 missing. No extras or hash or size differences. No historical evidence changes. No CI status inferred.

**Next checkpoint.** No new reproducible application failure remains from these checks. For M4 keep 7732945699 observe-only. Before evaluating wider intervention establish the pedestrian and unmapped-slot scope, full movement clearance and coordinated failure recovery. For M5 obtain an independent demand profile and specify the acceptable trade-off between ambulance travel and background waiting before changing the policy. For M1-START-001 the native arm64 launch remains unverified. For M1-ACCESS-001 the current Cloud exposes SSH only. The earlier HTTP 480 cause is unknown. Personal evaluation is deferred independently of development authorization.

## M5-QUEUE-003 · 23 December · Pre-entry waiting measured

At 4eda184 the [study](../tools/study_v6_entry.py) reconciled each arm's 374 scheduled IDs with actual insertions and pending vehicles. The queue integral matched individual waits in all 20 runs. Seven [tests](../tests/v6/test_v6_entry.py) passed. Seeds 42–46 reproduced the earlier records excluding wall-clock latency and the new fields. For seeds 47–51 the candidate reduced mean pre-entry wait by 2,118.7 vehicle-seconds and mean trip time loss by 2,984.47 vehicle-seconds. Mean report-to-hospital time increased by 1.1 s. [Paired data](v6-entry-20261223/paired.csv) and [limitations](V6_EVALUATION.md). No additional protected-window passages. Retain the runtime policy pending independent demand and a reviewed trade-off objective.

## M4-COVERAGE-003 · 23 December · Ordinary clearance measured

At 4457e05 extended `tools/check_v6_yield.py` with a 30 s warmup and read-back of ordinary signal changes, entry, exit and vehicle-length distance. With opposing slot 5 the turn entered at 38 s and remained inside at the first red sample at 45.5 s. Its front reached the exit at 46.5 s. A blocked turn waited for the next green. [Measurements and reproduction](v6-clearance-20261223/README.md). Both the prior yield and new clearance regressions passed in 14.49 s. No controller writes or package changes. Keep the second junction observe-only pending verified occupancy, pedestrian and cross-controller recovery contracts.

## M1-MAP-003 · 23 December · Crew framing and position source

At ebb0ebf both idle crews were [offscreen](v6-recovery-20261223/idle-before.png) at 390, 430 and 800 px ([six of eight cases](v6-recovery-20261223/idle-before.json)). Handover returned a SUMO endpoint but [described it as staged](v6-recovery-20261223/return-before.png) in [both action orders](v6-recovery-20261223/return-before.json). Crew now frames the selected idle ambulance once, preserves manual navigation across clock updates, labels confirmed hospital endpoints and shows paused dispatch on simulator failure.

Run `PYTHONPATH=. python tools/check_v6_idle_browser.py --output NEW_DIR` and repeat with `check_v6_arrival_browser.py` and a separate output. [Eight visible markers](v6-recovery-20261223/idle-after.json), under 0.5 CSS px from the rendered road, pan retained through a simulated tick. Inspected [mobile](v6-recovery-20261223/idle-after.png), [desktop](v6-recovery-20261223/idle-desktop.png) and [completed handover](v6-recovery-20261223/arrival-after.png). [Both orders](v6-recovery-20261223/arrival-after.json) returned COMPLETED with the correct source. See the release verification above.

## M1-START-002 · 23 December · Recoverable workspace startup

On 7406b0f initial HTTP 503 responses left [Citizen waiting indefinitely](v6-recovery-20261223/pending-state.png) and [Crew with controls over blank roads](v6-recovery-20261223/blank-roads.png). [None of the four roles could retry](v6-recovery-20261223/start-before.json). Startup in dashboard/v6/app.js now checks both reads, bounds them, keeps controls unavailable on failure and offers [Retry connection](v6-recovery-20261223/citizen-failure.png). It discards obsolete startup work on navigation.

[All four Chromium cases](v6-recovery-20261223/start-after.json) recovered with GETs only, no mission created and no page errors. Inspected the 390 px light and dark views including the [restored citizen pin](v6-recovery-20261223/citizen-ready.png). [Disposable server replacement](v6-recovery-20261223/restart.json) still required explicit reload. Run `PYTHONPATH=. python tools/check_v6_start_browser.py --output NEW_DIRECTORY`. M1-MAP-003 addresses the idle crew marker after successful recovery.

## M1-RECOVERY-003 · 23 December · Stalled arrival confirmation fixed

Started at clean fc1360a. With the post-accept GET held indefinitely, the [connected crew screen](v6-recovery-20261223/before.png) kept confirmation disabled despite [actual SUMO arrival at 74 s](v6-recovery-20261223/before.json). The write waited for a follow-up read with no deadline. This reproduces a possible cause of the 22 December symptom. No pending-request trace exists for that earlier timeout.

In dashboard/v6/app.js, state reads now time out after eight seconds. If no newer snapshot has arrived the workspace waits offline for the stream. The [intact acceptance](v6-recovery-20261223/intact.png) allowed explicit confirmation. A damaged acceptance reply still [required review](v6-recovery-20261223/before-ack.png). Both real Chromium journeys reached the assessment screen with exactly one accept and one confirmation. Reproduce with `PYTHONPATH=. python tools/check_v6_refresh_browser.py --output NEW_DIRECTORY`. All seven V6 HTTP tests passed. M1-START-002 covers failed first-page reads and interrupted startup.

## Release checkpoint · 22 December

Started at 9819c3adce5cd08dcadcb959a8c596b9fc5c5c68. Published 4abb232 (movement audit), 435a666 (failure state), a6d8bff (contention), ad0cdb6 (restoration), 1f3747d (focus) and [runtime ccc5cf7d0636d0f2a066d5c7160024d8d6d04cbb](https://github.com/arghsahai/CityBrain/commit/ccc5cf7d0636d0f2a066d5c7160024d8d6d04cbb). Verified each via remote lookup and fetch. The [final source package](V6_DELIVERY.md) passed CRC, all 112 Git and manifest comparisons, [fresh Linux installation, two actual SUMO legs, handover and shutdown](v6-release-20261222/package.json). SHA-256 `cbd765f186e9dcbf275867e790ce8f302d23301936599ad5c810a7a806e15645`.

[Expanded regression](v6-release-20261222/pytest.txt) returned 1 failed, 793 passed in 1468.20s (0:24:28). It began before the last browser fix with the same Python runtime and tests. [Historical integrity](v6-failure-20261222/integrity.json) remains the only failure with 2,172 expected, 24 present, 2,148 missing and no other discrepancies. Earlier archive counts were not rerun. Ten legacy scripts passed. [Browser results by revision](v6-failure-20261222/README.md) distinguish the earlier timeouts from the verified arrival fix. The final runtime also passed normal and interrupted priority. No CI claim.

**Next engineering checkpoint.** If incident confirmation stalls again, capture the pending write and connection state before restarting. For M4 keep 7732945699 observe-only. Check clearance across the two-part turn and continuous slot 4 green, account for unused slots 2 and 3, and specify failure handling across controllers before any expanded intervention. Require evidence for pedestrian scope and exit capacity. The M5 matched queue comparisons remain earlier evidence. An independent demand sample and explicit trade-off objective are still needed before changing eligibility. Native Apple Silicon execution, personal acceptance and private HTTP preview remain unverified. This Cloud advertised only SSH and the earlier 480 cause remains unknown.

## M3-REV-001 and M3-QA-001 · 22 December · Arrival handover fixed in both orders

A delayed review of a damaged hospital acknowledgment exposed a timing assumption in the transport browser script. It now measures actual movement immediately after acceptance. At arrival a second defect prevented handover. [Both action orders](v6-failure-20261222/order-before.json) sent revision 2 after the other workspace had committed revision 3. The screen labels stayed the same, so the callbacks stayed stale. The crew and hospital render keys now track each displayed transport ticket and revision. No automatic retry or server guard change.

[Both orders passed](v6-failure-20261222/order-after.json). The separate [four-role workflow](v6-failure-20261222/transport.json) measured five positions, second arrival at 201 s and handover at 209.5 s with one occupied bed. [Reproduction, earlier failures and screenshots](v6-failure-20261222/README.md) include one earlier incident confirmation timeout during concurrent testing whose cause remains uncertain. First full regression returned 790 passed and the historical failure.

## M1-FOCUS-001 · 22 December · Crew offer focus fixed

The damaged-response browser run timed out when repeated countdown updates detached the Accept button. At normal speed Chromium moved keyboard focus from Accept to the page body between 118 and 117 seconds remaining. The crew screen now updates the countdown text in place. A changed offer ID still replaces the controls and binds the new offer. The same normal-speed check kept focus. All eight damaged-response cases passed in Chromium with no page errors. The four acceptance cases each checked focus across a live countdown change. The script waits for the enabled acknowledgment instead of sampling it after an arbitrary 400 ms. No controller or backend change.

## M4-FAIL-004 · 22 December · Lost restoration read-back verified

[Two additional regressions](../tests/v6/test_v6_corridor.py) lost read-back after the actual TraCI program restoration command. In both cases the session froze with one attempt, no verified restoration, the accepted capacity unchanged and no further movement. The prior measured passage was preserved in the successful crossing case. The simulated blocked exit during clearance caused cancellation with zero grants and passages. Both checks passed in 49.75 s, separately from the earlier full-suite collection. No new defect or runtime change.

## M4-COVERAGE-002 · 22 December · Ordinary left-turn contention

On runtime 435a666, the [four observations](v6-movements-20261222/README.md) showed 2.5 and 4.5 s stopped inside the junction against slots 4 and 5. A held exit instead caused 10.5 s stopped before entry. [The regression](../tests/v6/test_v6_yield.py) independently reproduced all four traces in 13.98 s. This is a separate run after full-suite collection. No signal writes or eligibility change. Slots 2 and 3 remain unmapped, slot 4 continuously green. Keep 7732945699 observe-only pending a separate clearance and recovery contract. Package QA passed.

## M4-COVERAGE-001 · 22 December · Four ordinary movements verified

Started at clean 9819c3a. The [movement audit](../tools/audit_v6_movements.py) mapped signal slots 0, 1, 4 and 5 to request rows 0, 1, 2 and 3. All four owned TEST probes followed the predicted internal lane sequences and reached actual simulator arrival. The [observations](v6-movements-20261222/ordinary.json) reproduced in the regression, including the two-part left turn. Four rejection cases also passed. [Scope and timings](V6_SIGNAL_REVIEW.md). No signal or network changes. Additional shared-approach conflicts and the permanent green on slot 4 require separate clearance, simultaneous movement and recovery checks. Keep 7732945699 observe-only.

**M4-FAIL-003 · fixed after audit 4abb232.** During an owned SUMO hospital journey we injected loss of signal read-back one tick after the 107 s grant. Despite a terminal stop, the prior mission still had a live priority badge and maneuver. Citizen claimed ongoing care and Hospital inferred zero patients from a withheld summary. The coordinator regression and four-role browser assertion both failed before the fix.

The coordinator now withdraws transient guidance and pending requests. The four workspaces remove the active route, report the stop, preserve the last measured position and retain the accepted reservation without publishing an inferred patient count. Prior signal history remains visible as history. The new focused regression passed, including no further step, no passage or restoration claim, and unchanged accepted inventory. The interrupted Chromium workflow passed at 107.5 s and the ordinary priority journey reached handover at 142.5 s. Screenshots inspected. The earlier 33 targeted movement, corridor, eligibility and controller tests passed, as did ten legacy scripts. Historical validation still reports exactly 2,148 missing.

## AUTH-018 · Scheduled development and review

The owner explicitly authorized **all M1–M5 TEST implementation, integration and verification** on 18 December. Any earlier approval conditions in the work log are historical. Personal evaluation is deferred until the integrated product is ready. Both scheduled roles should use the [owner record](V6_USER_AUTHORIZATION_20261218.md) for authorization and separate acceptance evidence for correctness.

The branch guidance was published in 81b6e3c after fetching clean d129349. The existing scheduled prompts still reference earlier gates. Both direct runs to read the branch documents, which now explicitly record authorization for every milestone. Automation settings and roles remain unchanged.

**M4-COVERAGE-001 · isolation verified, expansion open.** With no new actionable M1–M3 finding in the current checkpoint, [the new corridor regression](../tests/v6/test_v6_corridor.py) checked the ordinary signal across the entire hospital leg. TraCI showed four mapped links in six slots and unchanged program, phase, state and switch timing across 196 samples, including downstream clearance, grant, actual passage and restoration. [Mapping, limitations and measured times](V6_SIGNAL_REVIEW.md). All 28 corridor, eligibility and priority controller tests passed in 45.98 s. The separately executed historical integrity test failed with 2,172 expected, 24 present and 2,148 missing. Zero extras, hash or size discrepancies. No runtime or bundle change. Full-suite and browser results below belong to the prior release.

**Next engineering action.** Keep 7732945699 observe-only. Before any wider priority experiment, independently check the four movement paths against the four request rows, including the two-part left turn, then validate conflict, clearance and failure handling. Do not infer eligibility from this isolation test. Prioritize any earlier reproduced defect and proceed with other independent requirements when blocked.

## Verified TEST checkpoint · 21 December

Started at 43e94c3878f50a06e26c004831e563a0a165794e. Published the [eligibility evaluation](https://github.com/arghsahai/CityBrain/commit/2d38f42ae69d9dc60c41173d43f6dcfa93d41ae7) and [runtime 2df58f3e6b8f4e82d516f5aaedf022fa54a8c89b](https://github.com/arghsahai/CityBrain/commit/2df58f3e6b8f4e82d516f5aaedf022fa54a8c89b). Verified each by remote lookup and fetch. This checkpoint changes evidence and documentation only.

[Delivery, screenshots and exact reproduction commands](V6_DELIVERY.md). The [fresh Linux extraction](v6-review-20261221/package.json) completed both SUMO legs at ×1, handover and clean shutdown. All 112 files passed Git, manifest and archive checks. ZIP SHA-256 `799c3220d2351131ad595c62bdded3f8718458507ef463e89c15fd88f85c9c62`. Nine browser scripts and all ten legacy scripts passed. [Full runtime regression](v6-review-20261221/pytest.txt) recorded 783 passed and one historical failure in 355.56 s. Exactly 2,172 expected, 24 present, 2,148 missing and no additional mismatches. The earlier archive split of 604 path matches and 1,544 absent was not re-audited. No CI claim. The [queue replay](v6-review-20261221/replication.json) reproduced every matched arm except wall latency. M4-CLOSURE-002 remains covered including first-leg notice and timer cleanup.

**Next checkpoint.** Personal testing is deferred independently of authorization. For M1-START-001 use the extracted ZIP on native Apple Silicon macOS 14+ and verify first setup, automatic browser opening and the four-tab handover. M1-ACCESS-001 remains open. This environment advertised SSH only, with no verified private HTTP preview or established cause of the earlier 480. Never expose the no-login service. For M4-COVERAGE-001 review movement conflicts, timing, pedestrian handling and recovery independently before enabling another simulated junction. Further policy changes need independent demand and an explicit ambulance delay versus background delay objective. No evidence supports changing the ten-second grant here.

## Investigation · 21 December

**M4-QUEUE-001 / M5-QUEUE-002 / M5-EVAL-001.** Starting at 43e94c3 with clean runtime e406fda. All six prior queue records reproduced except wall latency. [Eleven matched pairs](V6_EVALUATION.md) included link 4 and two closure cases. Two successful protected passages, four aborts and nine ineffective grants across both arms. The filter prevented three ineffective requests at a cost of 2–3 s per affected journey. Keep the controller unchanged. Six research tests passed. Original evidence preserved in place.

**M3-ACK-001 / M3-HOLD-001 / M3-PRIVACY-001.** Reproduced on the published runtime with actual SUMO. Closing the destination returned applied=true for ACCEPT despite ROUTE_LOST. Terminal failure stranded a provisional bed. A crew with no current assignment still received the completed assessment. All three fixes and the expiry contention case passed in the focused suite. The first browser pass confirmed HTTP 409 with the alternative booking. **M3-MAP-001** emerged during screenshot inspection. The new rejection notice obscured the mobile recenter control. A 390 px bounds check failed. The revised layout reserves space for the controls. The check then passed at 390, 430, 800 and 1440 px.

**Runtime checkpoint.** All 47 transport, assessment and server tests passed. The rejection is explicit and transactional, replacement F-3 succeeded, and a terminal simulator loss returns only pending units. Completed/failed missions no longer send private drafts or transport tickets to the former crew. The real Chromium ledger check observed a 0.41 px road and 0.17 px route offset at one moving position across three tracking views. Dispatch recovery, verified diversion, paired approaches, corridor, transport through handover and damaged replies passed. Ten legacy scripts exited zero. Historical integrity still fails with exactly 2,148 missing files. See the package checkpoint above.

## Prior delivery · 20 December

[Updated TEST release](V6_DELIVERY.md) from clean runtime e406fda14ff4a9528dc0ccf07b575a477aed22e4. Started at 55eefd6. The 112 packaged files match Git, CRC passed, and the [fresh Linux installation](v6-closure-20261220/package.json) completed both journeys, handover and shutdown. ZIP SHA-256 `e96c4da6eeb8b38e869cf5f4a389fcb2139b9d86ecb2c9b066c24aab87950a9c`. The later evaluation and documentation commits do not change the application.

**Next checkpoint.** The reproduced closure defects are resolved and the bounded showcase has been rehearsed. Personal evaluation remains open independently. Rehearse the extracted ZIP on Apple Silicon and report any issue by workspace, action and browser version. This Cloud session verified Linux only. No private HTTP portal was advertised and the earlier 480 remains unexplained. For further research, compare queue discharge against the fixed ten-second grant on other reviewed approaches before proposing a policy change. Do not infer signal success from restoration or change the timing contract based on these three cases.

## 20 December · M5-QUEUE-002 verified in 22e3f72

[Three paired queue comparisons and actual outgoing-lane measurements](V6_EVALUATION.md) use the e406fda runtime and read-only evaluation changes in 22e3f72. All three V6 exits occurred after restoration. In each case five vehicles were ahead at the start of the grant. V6 reduced hospital time by 0.5–4 seconds but added 3,770–4,381 vehicle-seconds of background loss. Trace and baseline matched apart from decision latency. The new regression failed on missing trace data before implementation. All three evaluation tests then passed. No controller changes.

## 20 December · M4-CLOSURE-002 fixed in e406fda

At 55eefd6, a TEST closure between offer and acceptance committed STARTING and stopped the simulator one tick later. In a separate owned SUMO session, closing the third edge after the first measured pose left the old path in TraCI at 1 s and stopped the session at 10 s, after the legal diversion had been missed. Three regressions failed on the original code. Acceptance now rechecks current route costs before reservation. A lost route releases the offer and retries legal dispatch. [Crew sees that no assignment was made](v6-closure-20261220/offer-lost.png). The worker checks hard closures before moving and reads back any [verified diversion](v6-closure-20261220/diverted.png). Hospital navigation clears first-leg notices and timers.

Verified 84 focused V6 and controller tests plus one separately collected hospital-leg regression, 10 legacy scripts, Chromium exception recovery, transport, priority and conflicting-approach checks. Integrity still fails with 2,148 missing, zero extra or changed. Full runtime suite 775 passed and one known integrity failure in 288.79 s. All eight browser scripts passed. The first original-browser command hit an existing output folder before startup and passed in a new directory. No historical inputs changed.

## Prior delivery · 19 December

[Private TEST release, verification, screenshots and walkthrough](V6_DELIVERY.md). M1–M5 verified within the retained Cloud/Linux pilot. Work started at b3fe962 and resumed on 19 December at d020eca. The clean runtime is `16bad6592212d9255b12daa19499583353d20414`. The conflicting-approach test at 22e1c0e and this publication leave the package sources unchanged.

* **M5-PACKAGE-001 verified.** CityBrain-V6-TEST-16bad65.zip, 459,851 bytes. [Manifest](v6-release-20261219/manifest.json) covers 112 Git-matched files. SHA-256 `0311ebddc2d2b24da75f0b20a4f225e93e674a3b8265bc0e10b0d0e707bb0ace`. Fresh extraction, dependency installation, ×1 SUMO journey through occupied handover, shutdown and a separate stepped priority probe passed.
* **M5-STREAM-001 fixed** in 16bad65. Four healthy tabs stayed connected. Replacement still required reload. **M5-RECOVERY-001 verified** in 17e4a30 and the final exception rehearsal. All eight browser scripts and ten legacy scripts passed. Full pytest had 769 passes and one historical-integrity failure. Of 2,172 expected files, 24 were present and 2,148 missing, with no extra files or content discrepancies among those present.
* **M4-CONFLICT-002 verified** in 22e1c0e. Two conflicting approaches, one grant, verified passage and restoration, both arrived. **M5-EVAL-001 published** in a79c7cb. [20 matched simulations](V6_EVALUATION.md) include two queued interventions without observed passage. All eight interventions restored the normal program. Only one mapped intersection is eligible for priority.

**Earlier checkpoint.** Personal testing remains open independently of development. Rehearse the extracted package on native Apple Silicon and record any reproducible issue with the step and browser version. Private Cloud preview access and the earlier 480 cause remain unverified. Independent review should check the queue trade-off and distinguish restoration from passage. Further research should vary seeds and routes before drawing broader conclusions. No live services or field deployment are authorized.

## Historical work log · earlier pending steps are superseded by the delivery above

**M4-CONFLICT-002 verified** · Real SUMO reported both conflicting approaches. 224 samples, zero simultaneous green or collision samples, one grant, observed passage, read-back restoration and two confirmed simulator arrival events. See V6_SIGNAL_REVIEW.md. Final release QA remains in progress.

**M4-CONFLICT-002** · The original two-ambulance regression exercised one route. Add a separate actual conflicting-movement check on links 0 and 4 with both vehicles observed, an exclusive grant, passage, verified restoration and two arrivals. No runtime or package change.

**M5-STREAM-001 fixed** · A forced 30 s SSE cutoff produced a [false disconnect in every workspace](v6-stream-20261219/before.json) during a healthy 36 s run. Keep the bounded streams open until shutdown, client close or socket failure. The [same check](v6-stream-20261219/after.json) now shows zero notices, [server replacement](v6-stream-20261219/restart.json) still requires reload and seven focused HTTP tests passed. Next rebuild the exact archive and repeat extracted Linux QA and full regression.

**M5-STREAM-001** · Inspecting the extracted dd4dbcf journey revealed a disconnected notice during otherwise successful hospital navigation. Four-workspace continuous browser check in progress against the 30-second stream lifetime. Rehearsal and shutdown passed on Linux. Full runtime suite 769 passed with one unchanged historical failure.

**M5-PACKAGE-001** · After a79c7cb, extend clean-archive verification through real hospital arrival and occupied handover. Verify manifest hashes and reject dirty release manifests. Source package acceptance remains pending until extracted execution finishes.

**M5-EVAL-001** · 20 measured records, all five arms and four demand profiles verified. CSV and SVG were reproduced from the saved JSON. [Results and limitations](V6_EVALUATION.md). Eight interventions restored, six confirmed passage. Heavy and queued demand incurred substantial background penalties. Zero switches in this matrix. Independent closure rerouting verified separately. Recovery increment 17e4a30 verified. Next verify exact clean source archive after full browser and suite checks.

**M5-RECOVERY-001** · Resumed at d020eca after Cloud restart, unpublished files preserved. Three new queue/recheck tests failed before implementation. All 12 coordinator and pending tests passed after the fix. 11 transport and pending tests passed including fresh report resumption and no replay after decline. A Chromium run with injected closures and restored costs showed a misleading idle heading. Corrected that and the missing pin. The [exception](v6-recovery-20261219/closed.png) and [automatic offer](v6-recovery-20261219/recovered.png) passed on rerun. M4 full result 763 passed, one known failure. M5 matrix complete, review and publication next.

**M5-RECOVERY-001** · Next reproduce fleet exhaustion and fresh-inventory recovery. Queue only while untried resources are busy. Retry on release, preserve declines and revalidate all offers. Verify monitor exception actions without manual ranking.

**M5-EVAL-001 runner** · Two focused tests passed including matched real A and V6 trips. The 20-run matrix is in progress. Use PYTHONPATH=. python tools/evaluate_v6.py --output NEW_DIR. No comparison conclusions until all rows checked.

**M5-EVAL-001 plan** · Runtime 5d8a74a. Compare A–D and V6 at fixed seed 42, matched staged incident and resources across four demand profiles, 20 s warmup and 240 s horizon. Measure simulator trip records including unfinished background vehicles. Count unsuitable first choices separately from actual protected bookings. No clinical or universal benefit claims.

**M4-SAFETY-001 / M4-DEMAND-001 / M4-PRIORITY-001** · Bounded review and verification complete for the single mapped junction. 73 focused tests passed including prior priority-controller checks, competing vehicles, actual reroute, simulator disappearance, spillback injection and read-back loss. Four-tab owned SUMO journey from report to occupied handover at 142.5 s passed. Inspected and corrected clipped H marker and rechecked. See [contract and evidence](V6_SIGNAL_REVIEW.md). The other signal stays ordinary. Full suite running.

**M5-EVAL-001** · Next implement matched distance, traffic, priority, hospital and integrated comparisons. Preserve original experiments separately. Verify output, publish limitations and test a clean bundle.

## Previous work log

**M4-DEMAND-001 / M4-PRIORITY-001** · Review in V6_SIGNAL_REVIEW.md. Opt-in demand, controller and rerouting adapter under test. First normal run with 20 s warmup saw actual request at 100, exclusive green 107, outgoing passage 110.5 and restoration 124. No priority was needed in four zero-warmup journeys. Next verify read-back loss, competing vehicles, spillback, cancellation and route application.

**V6-QA-001** · Reproduced an offer read race in the response checker. The assertion failed on an absent offer while the subsequently printed mutable mission already showed OFFERED. Fixed by using locked snapshots in the browser harness. Eight damaged response cases, M2 and M3 journeys passed on rerun. Original five workflows and restart checks passed. M3 UI commit 2cce6fc.

**M3-UI-001** · Verified four-workspace journey on top of b06dc92, including a damaged hospital acceptance response, acknowledgment and actual SUMO legs. [Acceptance and screenshots](V6_M3_ACCEPTANCE.md). Ten legacy scripts exited 0. Historical audit failed as expected with 2,172 expected, 24 present and 2,148 missing. Full suite initially could not collect because of a duplicate test basename. Renamed the V6 test and restarted. M3 full rerun 753 passed, one historical integrity failure in 304.76 s. Personal testing, native macOS and private preview remain open.

**M4-SAFETY-001** · Next inspect both retained signals, their conflict matrices, movement mapping and pedestrian representation. Restrict any predictive intervention to reviewed movements with actual TraCI read-back, verified clearance, bounded grants, passage and restoration. Add controlled background demand and route validation. Keep new evidence separate.

**M3-ALLOC-001 / M3-LEG-001** · Backend verified after authorization commit 9b663f1. 54 focused V6 tests passed, including two concurrent actual SUMO incidents competing for a bed, alternative holds, expiry, simulated acceptance, inventory and HTTP guards, second journey, handover and simulator loss. First run had one test spelling mismatch for DECLINED, corrected. UI checked in the next increment. Release suite and historical audit pending.

**AUTH-018** · Starting clean b3fe962 (GitHub verified), published Cloud revision 2. No recent issue/PR updates or commit comments found. V5, automation configuration, main and original research remain separate. Both scheduled roles should use this checkpoint. All older stop instructions below are historical.

**M3-ALLOC-001 / M3-LEG-001 / M3-UI-001** · Original plan. Extend the existing serialized transaction and simulator clock for provisional holds, freshness and version checks, explicit or simulated acceptance, failover and handover accounting. Verify concurrent last-unit contention, duplicate decisions and no release of occupied capacity. Start the second leg at the first verified endpoint, verify actual SUMO read-back and arrival, then crew confirmation, preparation and handover before reuse. Add scoped structured hospital summaries, resource reporting, real map and browser journey. Keep the M2 advisory path available. Next review M4 movement safety before enabling priority, then M5 integration and matched evaluation. No new milestone verification claimed here.

## Historical checkpoints

# Final bounded M2 checkpoint —15December2026 IST

**M2 VERIFIED in bounded Cloud/Linux, including the exact clean source archive. Personal M1 testing/acceptance is still PENDING_USER. Stop before M3.** User's15December authorization exception is recorded verbatim in V6_USER_HANDOFF_20261215.md; it authorizes bounded M2 without claiming personal acceptance.

Starting remote73f133322f007be0483546c970c2d53dd52f93da. M1 review fixes f497f08b4eb037ee48620eed500b129e2eaec868 and M2 runtime99adf232d530ea04caa3a4695e6563199f9a18a1 were committed/pushed separately and independently verified by ls-remote/fetch. The containing commit publishes post-runtime package QA/docs only. Download source remains the clean99adf23 runtime; original73f13332/c26e11fc packages are preserved.

| Stable finding | Current status / evidence / exact remaining action |
| --- | --- |
| M1-RECOVERY-001 | VERIFIED/PRESERVED; fresh session identity, stale-write rejection, late-response fence/no replay |
| M1-RECOVERY-002 | FIXED f497f08; reproduced null state/view errors, disabled/guarded initial and replacement controls; actual both-role restart PASS |
| M1-STATE-001 | FIXED f497f08; reproduced unreadable committed responses bypassing acknowledgment. Eight final report/accept cases PASS; M2 corrupt confirmation also blocks writes pending refresh+ack |
| M1-UX-001 | PRESERVED; original five map/navigation/shared-state/fallback/privacy workflows PASS |
| M1-START-001 | VERIFIED Linux exact clean99adf23 ZIP, fresh venv/path with spaces/default×1actual M1+M2/cleanup PASS. Native Mac/default-browser execution PENDING_USER |
| M1-ACCESS-001 | Private preview/480 UNVERIFIED; no changed supported portal/forward capability, unchanged browser blocker not retried. Internal current service/guards PASS; no public binding/guaranteed lifetime |
| M1-APPROVAL-001 | Personal M1 testing PENDING_USER; bounded M2 exception is authorization only, not acceptance |
| M2-OBS-001 | VERIFIED1–4anonymous TEST patients, bounded English/chips, negation/uncertainty/contradictions/unsupported warnings, explicit editable crew confirmation; no inferred ventilator |
| M2-STATE-001 | VERIFIED arrival+crew gate, assigned TEST ambulance, revision CAS, concurrent retained draft/reconciliation, uncertain writes, edit invalidation |
| M2-MATCH-001 | VERIFIED3fictional functional/resource/freshness/reachability profiles, combined demand, legal offline cost/provenance, exclusions, advisory revalidated selection/H focus; no reservation/acceptance/second leg |
| M2-PRIVACY-001 | VERIFIED default HTTP/SSE/Monitor/duplicate-report redaction, assigned-crew presentation scope and generic events; no browser storage/URL free text. Explicit loopback TEST only, not production authentication |

Actual changed-release validation:46focused V6 passed; full pytest745passed+1known historical-integrity failure in220.15s. Integrated actual-SUMO M1→M2 PASS, four measured positions/SUMO_ARRIVED_ID, real second crew tab, damaged confirmation and390/430/800/1440 light/dark evidence; original5browser PASS; extended restart PASS;8damaged report/accept cases PASS; tenlegacy exit0. Independent integrity2172expected/24present/2148missing, zeroextra/hash/size differences. Prior604archive-path matches/1544notfound remains documented baseline; no extraction/regeneration/skip/xfail/validator/manifest changes. [M1 findings](V6_REVIEW_20261215.md), [M2 acceptance/screenshots/limits](V6_M2_ACCEPTANCE_20261215.md).

Exact clean package: CityBrain-V6-M2-TEST-99adf23.zip,443996bytes,107hashed files, source99adf232d530ea04caa3a4695e6563199f9a18a1,dirtyfalse, CRC/all file hashes PASS. SHA256 d080049bf6412bed1d06c361c71f0a8b9a7445e377a546e323d69c619d6293fe. [Verification](v6-m2-20261215/package-verification.json) and [actual extracted Linux M1+M2/default×1/shutdown result](v6-m2-20261215/extracted-clean-package.json). Exact source ZIP itself was tested after extraction, not merely a similar working-tree archive. No credentials/runtime/private patient data/venv/research archives included. Mac native execution remains untested.

Primary loopback service was freshly started with zero missions and3fictional facilities; four routes200, actual SSE clock0.5→1.0/version2→3, invalid Host/Origin403. [Service check](v6-m2-20261215/cloud-service.json). Process lifetime after Cloud suspension is not guaranteed. No personal/private preview success or explanation of480claimed. The actual selected runtime was running/connected with source equal to latest published version; optional saved-config catalog lookup did not return before cancellation. No environment/config/automation/account migration occurred.

No partial implementation remains. Development check interruptions are documented in acceptance: duplicate test basename corrected; preliminary no-offer checker setup aborts without established cause, followed by clean final integrated/release/archive checks. No duplicate dispatch or field/clinical result is claimed.

**Exact next checkpoint:** deliver/download/extract the clean TEST ZIP, native Python3.12 on Apple Silicon/macOS14+, bash Start-CityBrain-V6.command; personally evaluate Citizen→actual navigation→arrival and Crew assessment→confirmed requirements→fictional advisory choice via V6_LOCAL_TEST.md. Keep M1 acceptance open, collect user feedback on M1/M2, and wait for explicit next scoped authorization before M3. Do not implement hospital reservations/notifications/second-leg/handover, priority, experiments or optional features from the schedule alone. Both automations, main/V5/PRs/history/original research remain preserved. No additional productive authorized increment remains after verified bounded M2.

## Previous session checkpoints (historical)

# Current session checkpoint —15December2026 IST

Starting73f133322f007be0483546c970c2d53dd52f93da, clean/fetched. Cloud restored, connected/running on latest published config revision2; Python/SUMO/TraCI/Chromium/Git verified. Explicit review handoff and authorization exception archived in V6_USER_HANDOFF_20261215.md. M1 personal acceptance remains PENDING_USER; bounded M2 authorized after these fixes; M3–M5 remain unauthorized.

| Stable finding | Current status / evidence / next action |
| --- | --- |
| M1-RECOVERY-001 | VERIFIED/PRESERVED; actual session identity, stale-write rejection, late committed response/no replay still pass |
| M1-RECOVERY-002 | REPRODUCED/FIXED in containing commit; null view/state errors after replacement. Guards/initial disabled controls, both-role restart/initialization regression PASS |
| M1-STATE-001 | REPRODUCED/FIXED in containing commit; headers were mistaken for decoded authoritative result. Eight actual committed report/accept damaged-body cases now require authoritative refresh+explicit acknowledgment; no duplicate dispatch demonstrated |
| M1-UX-001 | PRESERVED; original five map/SUMO browser scenarios pass |
| M1-START-001 | Linux launcher verified previously; updated final package will be built/tested after M2. Native Mac remains pending |
| M1-ACCESS-001 | Private preview/480 still UNVERIFIED; no changed supported capability, no repeated browser attempt; no public binding/guard weakening |
| M1-APPROVAL-001 | Personal testing still PENDING_USER; explicit bounded M2 authorization exception15December2026 is not acceptance |
| M2 implementation | AUTHORIZED/IN_PROGRESS; isolated assessment.py prepared but not yet wired or validated; exact next action below |

Actual M1 changed-release checks:18focused passed; original5browser PASS; extended restart/initialization/both-role regression PASS; final8damaged-response cases PASS; tenlegacy exit0. Full pytest717passed+1known historical failure in246.96s. Independent integrity audit2172expected/24present/2148missing, zeroextra/hash/size differences. No skipped/xfail/manifest/validator/research edits. [Reproduction and inspected screenshot](V6_REVIEW_20261215.md). One preliminary response checker setup aborted with an absent offer; clean repeated final eight-case check passed; no product root cause was inferred.

M1 runtime fixes are the containing commit and are published independently before M2 runtime integration. M2 partial file: citybrain/v6/assessment.py, not yet connected to coordinator/server/UI. Next: local deterministic extraction with negation/uncertainty/contradictions and up to4anonymous TEST patients; explicit version-fenced crew requirements;3fictional fresh/resource-aware/reachable facility candidates using legal pilot/offline traffic estimates; no reservation/acceptance/second leg/signal effects. Add meaningful unit/concurrency/privacy tests and actual M1→M2 UI journey/screenshots, rerun release checks, commit/push/verify M2 and build/test exact final clean source ZIP. Stop before M3. Both automations/configuration unchanged.

## Prior checkpoint, superseded where the authorization exception applies

# CityBrain V6 — current shared review checkpoint

**M1-RECOVERY-001 VERIFIED; personal evaluation/M2 approval remains PENDING_USER.** This increment starts from `1355b3e9ee55eb39ac066d7e6d5ec04f1996a798`; the containing fix commit is the updated runtime release. It replaces the earlier c26e11f runtime without expanding M1 scope. Work remains exclusively on the V6 feature branch in published CityBrain-V5-Cloud. Neither automation nor Cloud configuration was changed. No reviewer findings/approval were imported from another chat.

| Stable finding | Status | Published evidence / exact next action |
| --- | --- | --- |
| M1-UX-001 map input | FIXED / reverified | `eaaab1e`: anchored wheel/pinch/recenter preserved; original five V6 browser scenarios rerun and passed |
| M1-START-001 personal startup | VERIFIED ON LINUX / MAC PENDING | c26e11f one-click launcher retained; updated source bundle freshly extracted/installed in path with spaces, default×1 actual SUMO journey and cleanup passed. Native Mac/default-browser behavior still untested |
| M1-RECOVERY-001 replacement-session handling | FIXED / VERIFIED | [Actual reproduction, code contract, inspected before/after and results](V6_SESSION_RECOVERY.md). Per-session version context, stale mutation409 fence, clear old report/route, explicit reopening, old async result ignored, no replay |
| M1-ACCESS-001 private Cloud preview / reported480 | BLOCKED / UNVERIFIED | No advertised HTTP portal/forward tool. One newly offered browser startup attempted this run: same sandbox-disable error, no tab created. Updated internal loopback service works; this does not prove owner preview access or explain480. Retry only with changed capability/evidence; preserve guards |
| M1-APPROVAL-001 user evaluation | PENDING_USER | Personally test M1 and explicitly approve/revise the bounded [M2 plan](V6_M2_PLAN.md). Scheduled execution/tests are not approval. No injury/hospital/reservation/second-leg/priority implementation authorized |

## Current implemented increment and verification

Origin fetched and safely checked; starting1355b3e matched remote, clean before work. Repository read-only issue/commit-comment checks found no new findings or approval. Initially no8786listener/old launcher or SUMO processes remained. PID1 startup was later than the retained previous app log, which contained no traceback/shutdown. Consistent with runtime replacement; exact termination cause not established. Prior files were preserved. A new disposable session then exposed the reproducible old-tab version defect; a pre-work checkpoint recorded it before implementation.

An existing high-version tab ignored healthy lower-version snapshots from a replacement database. The regression failed before the fix. Coordinator now provides stable per-disposable-session identity; POST requires the matching identity before mutation. Client detects replacement before comparing versions, clears previous private selection/mission/map, closes the stream and increments async generation. Explicit Open fresh TEST session reload is required. A committed old report success released after replacement cannot repopulate or replay. Missing/stale-session writes return409. This is a context fence, not authentication; Host/Origin/loopback/JSON boundaries stay intact.

Actual changed-release results: **18 focused V6 passes;5/5 existing V6 browser scenarios;new replacement/late-success/no-replay browser regression PASS;fresh extracted default×1 package journey/cleanup PASS on Linux;10/10 legacy scripts exit0. Full pytest:717passed,1known historical failure,167.13s.** Independent historical audit:2172expected/24present/2148missing, zeroextra/hash/size differences. No skip/xfail, validator/manifest/evidence modification or regeneration. Prior604archive-path matches/1544notfound remain documented baseline, not newly restored evidence. [Durable evidence and inspected screenshots](V6_SESSION_RECOVERY.md).

Updated loopback launcher was safely started only after verifying this run's old owned process had zero missions. Internal citizen/crew/control/hospital return200; stable new session identity and actual SSE clock0.5→1.0/version2→3; invalid Host/Origin403. Service left running on127.0.0.1:8786; runtime suspension/lifetime not guaranteed. This is not a private preview link. Control remains read-only, Hospital a future gate. Routing stays781pilot edges; no M2/provider/clinical/signal change. Original Core/agents/planner/executor/research and main/V5/history/PRs preserved.

No partial implementation remains. The working-package test manifest honestly records starting1355b3e with uncommitted changes. The final source ZIP is built from the clean containing commit and its runtime hashes compared against the tested working package; exact download SHA/remote commit are reported in chat. Earlier c26e11f download is preserved. Git CLI fallback/author are unchanged; no account migration or Cloud-persistence change is claimed.

## Exact next checkpoint / stopping reason

Use the new source TEST ZIP and [personal setup/walkthrough](V6_LOCAL_TEST.md). Obtain actual Mac/Cloud-viewer user feedback; if a concrete M1 defect exists, reproduce and fix within M1 with evidence. If the user explicitly approves M2, record that exact authorization before implementing the bounded plan. Otherwise stop at M1-APPROVAL-001; no authorized productive implementation remains after this verified recovery fix. Do not retry unchanged access/provider/device blockers, append clock-only commits or treat scheduled runs as approval. Final remote verification and clean package publication are reported in chat after committing this checkpoint.

## Historical implementation checkpoints

### Initial first-slice checkpoint — 9 December 2026 IST

**M1 VERIFIED in bounded Cloud TEST execution; user evaluation/approval pending. STOP adding features.** The complete V6 project is not complete. See [actual acceptance/visual report](V6_ACCEPTANCE_20261209.md), [Mac setup/walkthrough](V6_LOCAL_TEST.md), [roadmap](V6_ROADMAP.md), [complete user requirements](V6_USER_REQUIREMENTS_20261209.md).

Started from clean fetched V5 `0158b926d9db012cae64d5a9d1cf86d40c4f7cb9`; created only `feature/citybrain-v6-intelligent-emergency-navigation`. Published Cloud source matches latest saved configuration, revision2, connected, SSH22only; no verified private HTTP portal. Main/V5/history/original research/Core/agents/executor/automations preserved. Existing V5 AGENTS is copied verbatim to V5_AGENTS_REFERENCE.md. No Cloud account/config migration is claimed.

1. Foundation commit **3a8f32e2cdff2ae9121084d583d8e9c8e8695c58**, pushed and independently verified by ls-remote/fetch: separate explicit loopback TEST service, disposable SQLite/durable versioned events, legal cost-aware two-resource offers, expiry/decline fallback, idempotence/concurrent acceptance, owned SUMO exact route read-back/movement/common clock/evidence-based arrival/terminal failure. Actual11 focused tests passed. This foundation alone was explicitly PARTIAL.
2. Product increment: entirely new map-first citizen/crew screens; explicit location permission/pin/confirm/report; SSE shared state; accept/navigate; actual route/position/estimated guidance/ETA/distance; pan/zoom/recenter; actual arrival/confirmation. Uncertain writes require authoritative refresh plus explicit acknowledgment; stale stream/location callbacks are fenced; navigation clears the page-local report selection. SVG roads/routes/poses share one Mercator projection. MapLibre builds were evaluated but not shipped after unacceptable Cloud alignment. Normal launch defaults to ×1 for usable personal testing. Control is a read-only monitor; Hospital is a future-phase gate, not a completed workspace.

Actual current proof: **11 V6 focused passes;4/4 integrated actual-SUMO Chromium scenarios; nine inspected screenshots; fresh minimal Linux installation/startup/clean shutdown; ten legacy scripts;4/4 V5 mission/crew/auth/HERE offline browser checks.** Full-suite final run: **710 passed +1 known historical failure**,167.63s; prior fresh run also710passes+known historical failure. Historical audit actually confirms2172expected/24present/2148missing, zeroextra/hash/size differences. Never claim full green. Prior604archive-path matches/1544notfound partition remains a documented baseline, not restored data. No evidence regeneration/extraction/manifest edits occurred.

Durable evidence: docs/v6-first-slice-20261209. Validation commands/limits/screenshots are linked in the acceptance report. Source research availability/actual abstract vs inaccessible-text review is in V6_RESEARCH_TRACEABILITY.md; no scientific novelty, clinical benefit or live traffic claim. First-slice routing remains781directed pilot edges/passenger proxy. No background traffic, new signal-priority behavior, genuine providers, paid requests, injury NLP/hospital/reservation/second-leg/PWA/full-control features were added.

Exact next action: **wait for the user to personally test M1** using V6_LOCAL_TEST. macOS and native private Cloud preview are not verified; Linux clean runtime is verified. Do not silently continue M2 or let an old V5 automation authorize V6. On explicit approval, record usability feedback and choose the next scoped milestone before implementation. Both automations remain unchanged; PR14 remains externally closed/merged, no replacement PR. Published Cloud configuration unchanged; V6 durability is the remote feature branch. Authenticated CLI fallback remains subhashinitunes0110 (pull/push true), author krishnaverma2025-byte with existing associated email; no author rewrite or fabricated migration.

## Manual access/unblock session — 10 December 2026 IST, M1 USABILITY/LOCAL PACKAGE DELIVERED; PRIVATE CLOUD ACCESS PENDING

Latest fetched V6 remains282438f; clean before work. User explicitly authorizes practical M1 access/usability fixes and local startup packaging, not M2 implementation or automation changes. Initial diagnosis: no8786listener/V6/SUMO process; direct request connection-refused/HTTP000, not480. Detached standard launcher now starts owned simulation on loopback. Cloud advertises SSH22only; no HTTP preview or forwarding tool. Shared Cloud browser startup tried twice, both fail with “the gaas-browser node_repl sandbox cannot be disabled”; no end-user preview success claimed. No evidence yet mapping480to a specific proxy status.

Session target was current listener/four routes/SSE/guards, concrete map-input fixes, one-click private Mac TEST bundle, extracted real SUMO/browser journey, screenshots/regressions and M2 plan only; actual completed results follow. Preserve V5/main/evidence and both automations. Mac execution stays untested.

Map-input increment VERIFIED: wheel/trackpad scrolling previously left rendered geometry unchanged while toolbar zoom worked. Added geographic cursor anchoring, two-pointer pinch without accidental report pins, midpoint-preserving camera zoom, keyboard+/− and gesture cleanup on navigation. Existing zoom/recenter and all four original actual-SUMO scenarios still pass:5/5 V6 browser scenarios,0page errors/external requests. No synthetic movement or MapLibre retry. Published map increment **eaaab1e27d584d26e0d79c8d1c8cfd7f31bcc686**, independently verified with ls-remote/fetch. The independently tested local startup/bundle increment is the containing package commit; actual remote SHA is reported in chat after push.

Local startup files in the separate package increment: Start-CityBrain-V6.command, tools/start_v6_local.py, tools/build_v6_test_bundle.py, tools/check_v6_bundle.py, tests/v6/test_local_start.py and local/M2 documentation.15focused V6 tests pass. Precommit source ZIP was extracted into a folder with spaces, installed fresh dependencies, ran the real×1SUMO citizen/crew journey through confirmed arrival and shut down successfully on Linux; native macOS/default-browser opening remain untested. Package source/evidence and Mac/M2 documentation are included in the containing commit; downloadable ZIP is built afterward with a clean source-commit manifest and tested-file hash comparison.

Startup/bundle increment VERIFIED on Linux, PERSONAL MAC/PRIVATE PREVIEW PENDING. New Start-CityBrain-V6.command wraps the original explicit local TEST launcher; isolated .venv-v6 setup, ready-state check, printed/opened URLs, occupied-port and existing-data refusal, scoped child shutdown. Build tool produces an allowlisted source ZIP with executable entry/complete retained network+metadata/hash manifest, excluding credentials, .git, venvs and experiments. Runtime requires native Python3.12/macOS14+ARM64; no Git/Codex CLI needed to run ZIP. Native macOS/default-browser opening is not tested. Docs/V6_LOCAL_TEST now gives ZIP, clean clone/safe update, dependencies, four conditional local URLs, exact troubleshooting and shutdown.

Actual current validation:15V6 focused tests pass (4new launcher/package regressions);5/5 V6 scripted Chromium scenarios pass (including emulated pinch/wheel anchoring and actual shared SUMO arrival); independently extracted source ZIP with a fresh venv in a path containing spaces completed default×1 real SUMO first journey and clean shutdown. Actual current mobile/desktop screenshots inspected; evidence docs/v6-access-20261210. These are project/headless tests, not a verified end-user Cloud preview. V5/full/historical/legacy matrices were intentionally not repeated without relevance to this access task; the known historical failure is carried unchanged, not hidden or fixed.

Private Cloud access remains BLOCKED/UNVERIFIED: startup absent at8786was proven; now launcher/SUMO/HTTP200four routes/SSEclock progress and403guards are verified. No480HTTP response was reproduced, so that exact UI/proxy value remains unexplained. Shared browser failed twice with the same sandbox-startup error; no HTTP portal/forwarding tool exists here. Optional owner Desktop viewer confirmation is pending, not assumed. Detached Cloud launcher is deliberately left running on127.0.0.1:8786; runtime suspension/after-task lifetime is not guaranteed. No public binding/proxy/Host-Origin weakening or environment/automation change.

M2 plan prepared in V6_M2_PLAN.md only: arrival-triggered observations, quick replies/local explainable extraction, multiple patients, mandatory human requirements confirmation and fictional reachable facility matching; no reservation/second leg/priority. Exact next checkpoint: user downloads/extracts source TEST ZIP, starts on native Python3.12/current Chrome, personally tests citizen→offer→SUMO route→arrival and gives feedback/explicit M2 approval. Both existing automations remain unchanged even though their old task targets V5. No later phase is implicitly authorized.
