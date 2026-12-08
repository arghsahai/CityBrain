# V6 first-slice delivery — 9 December 2026 IST

**M1: VERIFIED in Cloud, bounded synthetic TEST only. User evaluation/approval is still pending. V6 as a complete project is not finished.** This is a new citizen/crew application, not a collapsed V5 dashboard. It stops at crew-confirmed incident arrival. No later injury/hospital/priority features are authorized yet. Complete requirements are preserved in [the user specification](V6_USER_REQUIREMENTS_20261209.md); implementation boundaries and reuse decisions are in [architecture](V6_ARCHITECTURE.md), with [research review limits](V6_RESEARCH_TRACEABILITY.md).

## What actually works

A separate explicit `python -m citybrain.v6 --local-test` entry starts owned SUMO, disposable SQLite, two synthetic ambulances and the local-only service. Citizen chooses a pin or consents to location, confirms and reports. Transactional legal cost-aware dispatch offers a resource; Crew receives it through SSE, accepts/declines, or lets it expire for fallback. Acceptance reserves exactly one resource. A real SUMO vehicle receives the calculated directed route, verifies it by exact read-back, moves on retained Chennai roads, publishes measured positions/common clock and reaches its endpoint through an actual SUMO arrival event. Crew then explicitly confirms arrival. Citizen sees shared progress and position. The resource remains reserved at the site.

The new map fills the screen with contextual role sheets, clear action buttons, blue routes, distinct incident/ambulance symbols, pan/zoom/recenter, approximate next maneuver, ETA/distance/destination and readable light/dark surfaces. No coordinates, resource IDs, route approval, manual position progression, raw ranking JSON or login are required in normal TEST use. The monitor is read-only; Hospital explicitly explains its future gate. These are not four completed V6 workspaces.

New code: `citybrain/v6` (coordinator, owned simulation adapter, HTTP/SSE service, launcher), `dashboard/v6` (new role frontend), `tests/v6`, `tools/check_v6_browser.py`, `requirements-v6.txt`. Reused directly: PilotGraph, RouteScorer, PlanValidator, OfflineTraffic and geometry guidance helpers. Original Core/executor/agent/research paths remain unchanged; M1 does not instantiate the original full multi-agent runtime or claim an AI/ML optimization.

## Mandatory integrated acceptance

| Required step | Actual evidence / result |
| --- | --- |
| 1 One-command launch | Fresh Linux virtual environment installed only requirements-v6; default ×1 owned SUMO, two resources, four HTTP200 pages, clean SIGTERM shutdown |
| 2 Citizen without login | Separate browser context, explicit loopback TEST service |
| 3 Crew without login | Separate browser context, no credentials |
| 4 Select supported map point | Browser physically clicks map beside suggested pin; submitted coordinate differs from example |
| 5 Confirm and report | Both actual UI actions completed |
| 6 Backend creates incident | One transactional mission in actual SQLite-backed coordinator |
| 7 Automatic available resource selection | Legal weighted minimum-ETA offer, resource fenced while pending |
| 8 Notification without refresh | Crew offer arrives through EventSource snapshots |
| 9 Accept & navigate | Actual button mutates shared server state |
| 10 Actual route appears | Rendered retained geographic route; exact SUMO route read-back |
| 11 SUMO follows route | Actual owned TraCI process, multiple distinct measured poses |
| 12 Citizen shared status/position | Same mission and actual moving ambulance marker; desktop tracking screenshot |
| 13 Crew position/remaining route/ETA | Actual driving distance; estimated remaining time; rendered map/navigation |
| 14 Evidence-based arrival | SUMO arrived-ID event after observed route execution; no ETA arrival shortcut |
| 15 Crew confirms arrival | UI confirmation transitions AT_INCIDENT; Citizen updates automatically |

Additional regressions pass: concurrent/duplicate accept (one winner), duplicate reports, unsupported/nonfinite/outside pins, closed/unavailable legal routes, rollback, actual-clock offer timeout, second-resource fallback/decline exhaustion, SSE disconnect/reconnect, server-committed acceptance with lost response (later arrival write blocked until authoritative refresh/acknowledgment), terminal simulator failure/frozen time, deliberate clean-session restart, consented synthetic geolocation, recoverable out-of-coverage error, browser-back report privacy. Device GPS hardware and macOS were not exercised.

## Actual validation and limitations

- Focused V6 Python/HTTP/actual SUMO regressions: **11 passed**, 4.15s in the final focused run.
- Integrated V6 Chromium: **4/4 scenarios**, no page errors or external requests. Primary journey measured five distinct sampled actual positions; the Python journey also verifies multiple poses through arrival. [Machine-readable results](v6-first-slice-20261209/results.json).
- Full pytest: **710 passed +1 known historical failure**, 167.63s in the final run. The earlier fresh run was also710passes+1historical failure,190.95s. This cannot be described as a green full suite.
- Ten legacy compatibility scripts: **10/10 passed**. [Results](v6-first-slice-20261209/legacy.json).
- Fresh V5 browser compatibility: mission lifecycle/diversion, crew, auth/session safety and HERE offline replay **4/4 passed** with the Cloud Chromium adapter. Other older V5 browser counts are not claimed as new execution. [Results](v6-first-slice-20261209/v5-browser-results.json).
- Historical validator actually executed: **2172 expected /24 present /2148 missing**, zero extras/hash/size mismatches. [Summary](v6-first-slice-20261209/integrity.json). The previously audited missing-file split remains 604 archive path matches/1544 not found; no extraction, manifest edit or research regeneration occurred.
- Fresh minimal dependency installation, normal launcher/default speed and clean shutdown: [actual Linux result](v6-first-slice-20261209/clean-runtime.json). macOS/Safari/physical GPS remain untested.

Issues caught and fixed during implementation: HTTP response-header name collision; clock updates replacing buttons before a click; SVG hidden-attribute reflection; scene updates replacing stable map markers; citizen scene accidentally considering another mission after navigation; stale location/stream callbacks; uncertain committed writes bypassing later actions. The final browser regressions exercise the integrated effects rather than claiming success from static syntax.

MapLibre 6.21.0 and 5.7.1 were investigated with retained offline data. Cloud visual output did not meet road/DOM-marker alignment acceptance. The cause was not proven to be a library defect, and neither build is shipped. The dedicated SVG Mercator renderer plots roads/routes/actual poses through one projection and was visually inspected. This choice provides an immediately testable local map without paid tiles, API keys, WebGL dependence or framework migration.

Routing is **781 directed pilot edges**, passenger-access proxy, road-level matching, conservative 25m coverage. SUMO uses the compatible retained full network read-only, with demand only in a disposable directory. Map display is not citywide routing validation. Costs are offline traffic-assisted where available, otherwise explicitly estimated free-flow; the default run has no genuine traffic provider/background traffic or signal-priority intervention. ETA does not forecast every signal delay. Directions remain approximate geometry-derived TEST hints, not field navigation. Staged positions are synthetic; moving positions are actual SUMO. No hospital outcome or real dispatch is claimed.

V6 has no installable PWA/offline dispatch shell in M1. Offline roads do not mean an offline report was accepted. Writes pause on disconnect; unknown writes are not automatically replayed. Simulator failure is terminal; fresh launch/reopen is the supported recovery, not restoration of the failed mission.

## Actual visual walkthrough

All nine screenshots below were captured from the implemented application and inspected. Mobile390 and desktop1440 show meaningful states;430/800 widths were checked for overflow. Dark mode is a real confirmed-arrival screen. No mockups, reference-map assets or generated scene images are used. Navigation cards were shortened so destination, actual position/provenance and estimate limitations remain readable above the mobile footer.

1. [Citizen map](v6-first-slice-20261209/01-citizen-map-mobile.png)
2. [Selected location](v6-first-slice-20261209/02-citizen-pin-mobile.png)
3. [Crew notification](v6-first-slice-20261209/03-crew-offer-mobile.png)
4. [Citizen response timeline](v6-first-slice-20261209/04-citizen-tracking-mobile.png)
5. [Active navigation / actual moving ambulance](v6-first-slice-20261209/05-crew-navigation-mobile.png)
6. [Desktop route/navigation](v6-first-slice-20261209/06-crew-navigation-desktop.png)
7. [Citizen tracking actual movement](v6-first-slice-20261209/07-citizen-tracking-desktop.png)
8. [Actual arrival, explicit confirmation](v6-first-slice-20261209/08-crew-arrival-mobile.png)
9. [Confirmed arrival / dark theme / next-phase gate](v6-first-slice-20261209/09-crew-confirmed-dark.png)

![Implemented V6 mobile navigation](v6-first-slice-20261209/05-crew-navigation-mobile.png)

## Try it and governance

[Exact Apple Silicon setup, branch, one-command launch, four URLs, example pin and walkthrough](V6_LOCAL_TEST.md). Chrome/Chromium is the documented browser. macOS14+ARM64 SUMO1.27.1 wheel availability was checked; execution was verified only in Linux. No working private Cloud HTTP preview/tunnel was available: the instance advertises SSH22 only. No preview URL, unsupported CLI command or public exposure is claimed.

All work executed in published CityBrain-V5-Cloud. GitHub CLI authentication remains **subhashinitunes0110**, the user's authorized fallback; repository pull/push permissions were verified. Git author remains **krishnaverma2025-byte <krishna.verma2025@vitstudent.ac.in>**; no account migration or new credential persistence claimed. Foundation commit `3a8f32e2cdff2ae9121084d583d8e9c8e8695c58` was pushed and independently checked with ls-remote and fetch. Product delivery is the containing V6 branch commit; its actual remote SHA is independently verified and reported in chat after push.

V5 remains at `0158b926d9db012cae64d5a9d1cf86d40c4f7cb9`; main at `e0aea397cd8e973657e2ee03001743d796223a3b` as last checked. No history rewrite, merge, ownership/remote change, paid/HERE request, physical actuation or automation change. PR14 was independently confirmed closed/merged on1December2026; no PR was created/reopened/retargeted.

**Stop / exact next checkpoint:** personally run the V6 citizen→offer→actual navigation→arrival journey and assess usability. Record your feedback before further product work. Only after explicit approval may M2 crew observations/fictional facility requirements begin; reservations, hospital second leg, predictive signals, full control centre, new research evaluation and optional features remain unimplemented and unauthorized now.
