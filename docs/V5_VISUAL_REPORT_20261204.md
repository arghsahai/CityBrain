# CityBrain V5 map-first product increment — 4 December 2026

**Status: partially implemented overall redesign, substantial implemented product increment.** Actual application captures, not mockups. Existing plain JavaScript/Cesium/SVG stack retained. New original light/dark tokens, navigation blue, neutral rounded cards, compact bars, mobile safe areas, touch controls, navigation HUD, camera controls and contextual mission sheet. No commercial map/provider calls.

Crew now has approximate geometry-derived next guidance, estimated minutes/distance, destination/review state, initial route fit, recenter/zoom/north, explicit arrival and contextual assessment. Citizen has a cleaner reporting/location/confirmation sequence and private timeline. Hospital has identity/capacity/capability/freshness/reservation cards and prioritized individual incoming decisions. Control has operations section navigation, advanced single-resource disclosure, readable selectable resource cards with actual distance/position/source and explicit assignment. Camera focus shows the actual selected resource; refreshing does not reset user zoom. Safety gates, separate route approval and explicit arrivals remain authoritative on the server.

The harness captures **64 meaningful screenshots**: eight states × four widths (390, 430, 800, 1440) × light/dark. No horizontal document overflow, page errors or external/provider requests. Full-size representative captures and contact sheets were inspected, catching and correcting premature route fitting, raw object provenance, tiny/overlapping map labels, buried assessment, and invalid crew actions. Receipt fields/mission selectors are masked; transport cards expose only a short reference. Mask rectangles are evidence sanitization, not application rendering. Baseline had a single dark design; light-theme baseline is not claimed.

[Download all 64 sanitized captures and result JSON](v5-visual-20261204/responsive-matrix.zip). Archive SHA256: `afea00cc9aabbefde4bdbd3ead325b14945c6052e8fb589c4e9e2d9f2877ba21`.

| State | Before where safely available | Implemented after |
| --- | --- | --- |
| Crew navigation | [390 dark](v5-visual-20261204/before-crew-navigation-390-dark.png) | [390 light](v5-visual-20261204/crew-navigation-390-light.png), [430 dark](v5-visual-20261204/crew-navigation-430-dark.png) |
| Accident-site assessment | — | [390 light](v5-visual-20261204/crew-assessment-390-light.png) |
| Citizen reporting | [390 dark](v5-visual-20261204/before-citizen-report-390-dark.png) | [390 light](v5-visual-20261204/citizen-report-390-light.png) |
| Citizen private timeline | — | [430 dark](v5-visual-20261204/citizen-timeline-430-dark.png) |
| Hospital individual acceptance | — | [430 light](v5-visual-20261204/hospital-acceptance-430-light.png) |
| Control resource selection | [1440 dark](v5-visual-20261204/before-control-resources-1440-dark.png) | [1440 light](v5-visual-20261204/control-resources-1440-light.png) |
| Active shared mission route | — | [1440 dark](v5-visual-20261204/control-route-1440-dark.png) |
| Actual isolated SUMO recording | — | [800 dark](v5-visual-20261204/sumo-recording-800-dark.png) |

Validation executed for this increment: full pytest **596 passed / 1 historical failure** (136.25 s); **all 13 existing browser workflows passed**, including both shared mission legs, acceptance, GPS, HERE replay and authentication/recovery. All **ten legacy scripts passed**. New visual workflow validates actual resource selection without assignment, real-coordinate focus, zoom retention through refresh and all role/state/width/theme captures. Strengthened connection regression specifically commits ASSIGN, loses its response, reconnects and blocks a second mutation until acknowledgment. JavaScript syntax/diff reviewed. Historical audit remains 2172 expected / 24 present / 2148 missing, no extra/hash/size changes, original manifest/archive fingerprints unchanged; CLI exits 1.

Unfinished acceptance: further role-specific action grouping and mobile interaction polish; actual alternatives only when available; richer traffic and route-change presentation; complete install/access validation; wider licensed routing import/validation; moving simulation replay beyond final-state cards into actual recorded motion; final full integrated disruption rehearsal across redesigned roles. Current SVG labels may still meet map-overlay boundaries; controls allow deliberate zoom/focus and no address/coverage/maneuver is invented. Current 781-edge directed pilot remains the routing boundary. SUMO is saved isolated synthetic replay, not live Chennai/physical telemetry; normal 70 s versus priority 51 s comes with background mean time loss rising 10.01→19.38 s in this pair.
