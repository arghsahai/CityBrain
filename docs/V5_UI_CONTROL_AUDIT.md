# Four-role control and card audit — 5 December simplification sprint

Inspected actual index.html, workspaces.js, missions.js, product.js, route_review.js and screenshot evidence. Every static interactive element is inventoried below, with dynamic controls/cards separately. Classification describes the intended default context, never authorization. IDs/handlers, API gates and research functions are preserved. A status editor can be essential within a contextual disclosure rather than always visible.

| Role | Essential / contextual default | Advanced / diagnostic | Current sprint status |
| --- | --- | --- | --- |
| Citizen | Map or explicit device consent, selected point/confirmation, minimal report, private response timeline/recovery/forget | Numeric coordinate recovery, separate role sign-in | Verified map-first default and private/native recovery; see sprint evidence |
| Crew | Map/HUD, destination/remaining ETA/distance, next action, route warning, explicit arrivals, assessment/hospital decisions, GPS consent/stop | Manual position/edge recovery, full steps/history/source | Verified manual recovery/details disclosures and primary GPS cleanup |
| Hospital | Identity/freshness/capacity, individual qualified incoming decision, accepted/reserved TEST capacity | Detailed request history/source/IDs | Verified incoming/accepted/history groups, contextual editor/source, focus and qualification/expiry preservation |
| Control | Selected mission, next decision, actual resource cards/focus, exact approval, explicit assignment, cancellation/recovery | Manual coordinates/edge/facility IDs, fleet enrollment, legacy one-resource route tools, raw agent/history evidence, simulator diagnostics | Stage simplification under verification |

## Complete static inventory

| Control / semantic action | Element | Classification |
| --- | --- | --- |
| `#workspace-actions` | a | Essential in its scoped user workflow |
| `http://127.0.0.1:8770` | a | Redundant primary navigation; retained research context |
| `tel:108` | a | Essential in its scoped user workflow |
| `https://chennai.nic.in/helpline/` | a | Essential in its scoped user workflow |
| `connection-retry` | button | Contextual action / recovery |
| `connection-reviewed` | button | Contextual action / recovery |
| `/citizen` | a | Contextual action / recovery |
| `/crew` | a | Contextual action / recovery |
| `/hospital` | a | Contextual action / recovery |
| `/control` | a | Contextual action / recovery |
| `pilot` | button | Advanced authorized operator / manual TEST recovery |
| `city` | button | Advanced authorized operator / manual TEST recovery |
| `tiles` | button | Advanced authorized operator / manual TEST recovery |
| `flat` | button | Advanced authorized operator / manual TEST recovery |
| `report-pin` | button | Contextual action / recovery |
| `ambulance-pin` | button | Advanced authorized operator / manual TEST recovery |
| `longitude` | input | Advanced authorized operator / manual TEST recovery |
| `latitude` | input | Advanced authorized operator / manual TEST recovery |
| `location` | button | Essential in its scoped user workflow |
| `location-cancel` | button | Essential in its scoped user workflow |
| `incident-type` | select | Essential in its scoped user workflow |
| `description` | textarea | Essential in its scoped user workflow |
| `confirm` | input | Essential in its scoped user workflow |
| `report-form:submit` | button | Essential in its scoped user workflow |
| `token` | input | Essential in its scoped user workflow |
| `login-form:submit` | button | Essential in its scoped user workflow |
| `logout` | button | Essential in its scoped user workflow |
| `position-from-pin` | button | Advanced authorized operator / manual TEST recovery |
| `direction-choice` | select | Contextual action / recovery |
| `direction-confirm` | button | Contextual action / recovery |
| `incident-choice` | select | Advanced authorized operator / manual TEST recovery |
| `leg` | select | Advanced authorized operator / manual TEST recovery |
| `at-incident` | input | Advanced authorized operator / manual TEST recovery |
| `require-icu` | input | Advanced authorized operator / manual TEST recovery |
| `require-trauma` | input | Advanced authorized operator / manual TEST recovery |
| `recommend` | button | Advanced authorized operator / manual TEST recovery |
| `legacy:APPROVED` | button | Advanced authorized operator / manual TEST recovery |
| `legacy:ACKNOWLEDGED` | button | Advanced authorized operator / manual TEST recovery |
| `legacy:ARRIVAL_REPORTED` | button | Advanced authorized operator / manual TEST recovery |
| `legacy:CANCELLED` | button | Advanced authorized operator / manual TEST recovery |
| `accepting` | select | Essential in its scoped user workflow |
| `trauma` | select | Essential in its scoped user workflow |
| `icu` | select | Essential in its scoped user workflow |
| `beds` | input | Essential in its scoped user workflow |
| `facility-oxygen` | input | Essential in its scoped user workflow |
| `facility-isolation` | input | Essential in its scoped user workflow |
| `hospital-notes` | textarea | Essential in its scoped user workflow |
| `hospital-form:submit` | button | Essential in its scoped user workflow |
| `hospital-qualified` | input | Essential in its scoped user workflow |
| `test-edge` | select | Advanced authorized operator / manual TEST recovery |
| `test-condition` | select | Advanced authorized operator / manual TEST recovery |
| `traffic-test` | button | Advanced authorized operator / manual TEST recovery |
| `citizen-id` | input | Contextual action / recovery |
| `citizen-check` | button | Essential in its scoped user workflow |
| `citizen-clear` | button | Essential in its scoped user workflow |
| `crew-id` | input | Advanced authorized operator / manual TEST recovery |
| `crew-ambulance` | input | Advanced authorized operator / manual TEST recovery |
| `crew-enroll` | button | Advanced authorized operator / manual TEST recovery |
| `crew-revoke` | button | Advanced authorized operator / manual TEST recovery |
| `crew-issued-token` | input | Advanced authorized operator / manual TEST recovery |
| `crew-show-token` | button | Advanced authorized operator / manual TEST recovery |
| `crew-clear-token` | button | Advanced authorized operator / manual TEST recovery |
| `mission-refresh` | button | Contextual action / recovery |
| `mission-choice` | select | Contextual action / recovery |
| `driver-edit-position` | a | Contextual action / recovery |
| `gps-consent` | input | Essential in its scoped user workflow |
| `gps-start` | button | Essential in its scoped user workflow |
| `gps-stop` | button | Essential in its scoped user workflow |
| `driver-reassess` | button | Contextual action / recovery |
| `driver-speak` | button | Contextual action / recovery |
| `fleet-id` | input | Advanced authorized operator / manual TEST recovery |
| `mission-incident-edge` | input | Advanced authorized operator / manual TEST recovery |
| `mission-edge` | input | Advanced authorized operator / manual TEST recovery |
| `fleet-save` | button | Advanced authorized operator / manual TEST recovery |
| `fleet-unavailable` | button | Advanced authorized operator / manual TEST recovery |
| `mission-rank` | button | Contextual action / recovery |
| `mission:VERIFY` | button | Contextual action / recovery |
| `mission:ASSIGN` | button | Contextual action / recovery |
| `mission-route` | button | Contextual action / recovery |
| `mission:APPROVE` | button | Contextual action / recovery |
| `mission:START` | button | Contextual action / recovery |
| `mission-position` | button | Advanced authorized operator / manual TEST recovery |
| `crew-confirmed` | input | Essential in its scoped user workflow |
| `mission:ARRIVE` | button | Contextual action / recovery |
| `patient-count` | input | Essential in its scoped user workflow |
| `crew-icu` | input | Essential in its scoped user workflow |
| `crew-trauma` | input | Essential in its scoped user workflow |
| `crew-urgency` | select | Essential in its scoped user workflow |
| `crew-transport` | input | Essential in its scoped user workflow |
| `crew-oxygen` | input | Essential in its scoped user workflow |
| `crew-isolation` | input | Essential in its scoped user workflow |
| `crew-logistics` | select | Essential in its scoped user workflow |
| `crew-qualified` | input | Essential in its scoped user workflow |
| `mission:ASSESS` | button | Contextual action / recovery |
| `mission:COMPLETE_NO_TRANSPORT` | button | Contextual action / recovery |
| `hospital-rank` | button | Contextual action / recovery |
| `mission-hospital` | input | Advanced authorized operator / manual TEST recovery |
| `mission:REQUEST_TRANSPORT` | button | Contextual action / recovery |
| `mission:CANCEL_TRANSPORT` | button | Contextual action / recovery |
| `mission:RESELECT_HOSPITAL` | button | Contextual action / recovery |
| `mission:CONFIRM_HOSPITAL` | button | Contextual action / recovery |
| `mission:CANCEL` | button | Contextual action / recovery |

## Dynamic controls and cards

| Component / selectors | Classification and disposition |
| --- | --- |
| theme-toggle; map-north/zoom-in/zoom-out/recenter/fit | Essential theme/map controls, actual geometry/position only; polling must not reset camera |
| Map layers & coverage / pilot/city / optional OSM / map-footer | Advanced display/provenance; city display is not routing coverage; external tiles explicitly opt-in |
| Journey HUD / maneuver / remaining metrics / destination | Essential crew navigation, approximate geometry only; unnamed roads now use the mapped TEST road while retaining edge IDs in advanced data |
| Mission summary / control-next / control-empty / stage actions | Essential/contextual; stage relevant only, original approval/staleness/busy/recovery gates remain |
| Resource recommendation cards / fleet-ranking | Contextual selection and actual-position focus; never automatic assignment; ETA/distance/availability/source/suitability limitations retained |
| Fleet cards / fleet-enrolment | Contextual real TEST position focus; advanced scoped enrollment and secret reveal/clear; no hidden credential logs |
| Route-review / estimate sources / mission-disruption edge/condition/apply | Essential exact review/current approval lock; source evidence expandable; synthetic shared disruption uses original gated APIs |
| Assessment card / hospital candidates / transport status | Contextual explicit qualified TEST assessment/destination; never diagnosis/admission |
| Facility-summary / facility-reservations / request decision cards | Essential scoped state, expiry/capacity/reservations and individual qualified decisions |
| Acceptance history / mission-detail / history / crew-list / raw comparisons and agents | Developer diagnostic or authorized advanced research evidence; never primary JSON |
| Selected citizen point / receipt timeline | Essential/contextual location/status, no invented address or public private-crew/route projection |
| Connection retry/acknowledgment / directed-road choice | Essential recovery, never buried with diagnostics; uncertain writes stay blocked until refresh+explicit acknowledgment |
| Saved signal replay arm/time/play / junction states | Contextual separate Simulation workspace, saved synthetic provenance; raw telemetry advanced; no browser actuation |
| Operations navigation | Essential six sections: Incidents, Active missions, Fleet, Hospitals, Traffic, Simulation |

Redundant primary presentation consists of simultaneous inactive stage forms, repeated technical summaries and numeric/JSON-first input. Only presentation is removed or relocated; original agents/planner/research and authorized tools remain. Each role requires separate functional/keyboard/responsive evidence before calling this fully implemented.

### Directed-road recovery follow-up

New dynamic contextual controls: `mission-road-candidate` selects/previews an actual server candidate; `mission-road-confirm` prepares an existing recovery field without a write/replay; `mission-road-dismiss` clears candidates/returns focus. Exact edge identifier remains advanced. Candidate context is bound to auth generation/credential/mission/coordinates/resource, invalidated on changes/logout/uncertainty. The original102 static-control inventory remains the audited starting inventory, not an inflated final static-control count.
