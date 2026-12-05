# CityBrain V5 rendered visual acceptance — 6 December 2026

Actual Cloud Chromium screenshots, not mockups, reference assets or live telemetry. The four-role map-first redesign is implemented for the bounded offline TEST showcase. This session refines its actual account, submission, facility editing, waiting and recovery experience; the map-first foundation already existed at starting998e1b0 and is not claimed as newly built here. Native/private-device and field acceptance remain unverified.

## Before and after

| Actual starting state | Actual implemented change |
| --- | --- |
| [Control390 before](v5-master-20261206/control-before-390-light.png), [desktop before](v5-master-20261206/control-before-1440-dark.png) on998e1b0 | [Compact account390](v5-master-20261206/control-account-390-light.png); explicit account switching, direct Sign out, human scope and keyboard recovery in6a348e1 |
| Full sign-in form remained primary after authentication | [Crew430dark](v5-master-20261206/crew-account-430-dark.png), [hospital800light](v5-master-20261206/hospital-account-800-light.png), [citizen1440light](v5-master-20261206/citizen-account-1440-light.png) |
| Reproduced late citizen success replaced newer receipt; no safe pending/new-draft presentation | [Sending390](v5-master-20261206/citizen-sending-390-light.png), [new draft preserved1440dark](v5-master-20261206/citizen-recorded-draft-preserved-1440-dark.png), [unknown outcome430dark](v5-master-20261206/citizen-uncertain-outcome-430-dark.png) in0d64cbc; no fabricated before screenshot of a transient defect |
| Earlier facility acknowledgment overwrote newer draft | [Newer draft390](v5-master-20261206/facility-newer-draft-390-light.png), [pending430dark](v5-master-20261206/facility-save-pending-430-dark.png) in70c7509; feedback placed beside actual editor after inspection |
| Existing mission write lock had no waiting explanation | [Control390](v5-master-20261206/control-mission-pending-390-light.png), [crew430dark](v5-master-20261206/crew-mission-pending-430-dark.png) in7247a2f; cleanup remains reachable |
| Endpoint changed graph but old map stayed actionable | [Explicit matching-map reload390](v5-master-20261206/network-changed-read-390-light.png), [write rejection1440dark](v5-master-20261206/network-changed-write-1440-dark.png) in1603af5 |

## Complete shared-state primary views

| Meaningful actual state | Representative capture |
| --- | --- |
| Citizen confirmed-location reporting | [390 light](v5-master-20261206/citizen-report-390-light.png) |
| Citizen private completion timeline, receipt masked | [430 dark](v5-master-20261206/citizen-completed-430-dark.png) |
| Control selectable reachable resource recommendations | [800 light](v5-master-20261206/control-resources-800-light.png) |
| Control exact mission-route review | [1440 dark](v5-master-20261206/control-route-review-1440-dark.png) |
| Crew active incident navigation | [390 light](v5-master-20261206/crew-incident-navigation-390-light.png) |
| Crew accident-site assessment | [430 dark](v5-master-20261206/crew-assessment-430-dark.png) |
| Hospital individual transport acceptance decision | [800 light](v5-master-20261206/hospital-acceptance-800-light.png) |
| Crew active confirmed-hospital navigation | [1440 dark](v5-master-20261206/crew-hospital-navigation-1440-dark.png) |
| First-use guide, current profile and safe role entry | [Pilot390](v5-master-20261206/start-pilot-390-light.png), [expanded1440dark](v5-master-20261206/start-retained-expanded-test-1440-dark.png) |
| Actual saved SUMO active grant | [430 dark](v5-master-20261206/signal-matched-430-dark.png) |
| Actual route-change cancellation/restoring | [800 light](v5-master-20261206/signal-route-change-800-light.png) |
| Terminal failure, earlier read-back and no restoration claim | [390 light](v5-master-20261206/signal-readback-failure-390-light.png) |

The [80-image shared-role sweep](v5-master-20261206/shared-showcase-80.zip) contains ten actual states ×390/430/800/1440 ×light/dark. SHA256 `39c1d79fe3304fa044bf52f8b205c9d73babd520b007b965a249d6a82709caf9`. Captured on6fa5c8d; subsequent facility-save and pending-only presentation changes have separately captured/inspected24 and16-image matrices, and early GPS cleanup changes no presentation. Both-profile current functional rehearsals pass after the mission presentation change. The expanded visual primary sweep from5December is preserved in V5_SPRINT_20261205.md; it is not represented as recaptured today.

All ten primary-state contact sheets were actually inspected, as were both theme review sheets for each changed-state matrix. Checks include horizontal overflow, label collisions, focus/keyboard, useful status text and route/provenance. Full mobile error/editor and representative SUMO active/cancellation/failure images were inspected. Technical history, manual recovery and credential switching remain expandable rather than deleted. Automatic polling preserves user camera; a new leg deliberately does not reset it, so use Fit route to frame a changed route or Recenter for actual TEST position. Displayed coverage never implies graph reachability.

## Bounded accessibility and privacy

[Actual Chromium audit](v5-master-20261206/accessibility-current.json): no unnamed visible controls in 37 citizen / 30 crew / 34 hospital / 82 control default/expanded-disclosure samples. Computed sampled small-text palette minimum 4.969:1 light / 4.718:1 dark. Delayed action statuses use dedicated polite announcements and remain outside inert forms; repeated polls do not recreate the same waiting announcement. Keyboard/focus/disclosure and exact-route recovery checks pass. This is not comprehensive WCAG, screen-reader, native-device or field certification.

Matrices include only whitelisted sanitized screenshots and result JSON, never private access files. Receipt/credential/mission identifier fields are masked. TEST resource aliases and retained public geographical data are deliberate demonstration content. No paid provider or physical actuation is used.
