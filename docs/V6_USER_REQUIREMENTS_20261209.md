**Standing authorization, 18 December 2026.** [Owner instruction](V6_USER_AUTHORIZATION_20261218.md) supersedes all earlier intermediate approval holds below, including the 9 and 15 December scopes. Continue M3, M4 and M5 in sequence with independent verification. Personal testing remains pending. Neither Mac execution nor production readiness is established.

<!-- User-provided V6 specification, preserved verbatim below. First-slice authorization and later approval gate are in sections25/31. No later phases authorized by this archival copy. -->

# CITYBRAIN V6 — INTELLIGENT EMERGENCY NAVIGATION AND AUTONOMOUS COORDINATION

## 1. IMPORTANT CHANGE IN PROJECT DIRECTION

The user has personally attempted to use CityBrain V5 and is dissatisfied with the application.

Despite substantial automated verification, the existing dashboard exposes too many unnecessary options, manual operations, engineering parameters and technical controls.

The existing application does not meet the user's actual product expectations.

Do not treat previously passing V5 acceptance tests as proof that the user-facing product is satisfactory.

The user has now reviewed and approved a revised CityBrain product vision.

Our new objective is:

Build an intelligent emergency-response navigation application with the simplicity of Google Maps, supported by autonomous ambulance dispatch, injury-aware hospital allocation, resource reservation, predictive emergency traffic coordination and an integrated SUMO digital twin.

The software should hide engineering complexity rather than requiring ordinary users to understand it.

The system should perform most coordination decisions automatically.

## 2. DEVELOPMENT ENVIRONMENT AND REPOSITORY GOVERNANCE

Environment: CityBrain-V5-Cloud, using the existing published managed environment.

Repository:
https://github.com/arghsahai/CityBrain

Existing V5 reference branch:
feature/citybrain-v5-showcase

Last independently verified V5 remote SHA:
0158b926d9db012cae64d5a9d1cf86d40c4f7cb9

Preferred contribution identity:
krishnaverma2025-byte

Create a separate development branch:

feature/citybrain-v6-intelligent-emergency-navigation

First fetch the actual latest V5 revision.

If the V6 branch already exists, inspect and safely resume it instead of creating another branch.

Preserve the V5 branch and all existing research history.

Do not modify main.

Do not force-push, merge branches, rewrite history, overwrite teammate contributions or create replacement pull requests without authorization.

Do not modify either existing daily automation during this session.

The old V5 scheduled development must not be assumed to authorize changes to V6. Future automation migration will be handled separately after user approval.

## 3. RECOVER AND AUDIT EXISTING IMPLEMENTATION

Before implementation, inspect:

- AGENTS.md.
- Current repository structure.
- Existing CityBrain Core.
- Ambulance, traffic, hospital, police and signal agents.
- Routing and route-recalculation algorithms.
- Chennai road networks.
- Pilot 781-edge graph.
- Expanded 4,672-edge graph.
- Existing SUMO scenarios.
- Existing TraCI integration.
- Existing signal-priority controller.
- Existing mission and hospital resource models.
- Current frontend.
- Existing event and state-management architecture.
- Existing launcher and local setup documentation.
- Original research experiments.
- V5 progress and acceptance documentation.

Identify reusable components.

Classify existing components as:

- REUSE_UNCHANGED
- REUSE_WITH_ADAPTER
- EXTEND
- REPLACE_FRONTEND
- LEGACY_RESEARCH_ONLY

Do not discard validated algorithms simply because the existing interface is unsatisfactory.

Preserve the useful research and backend implementation while replacing the unsuitable interaction model.

Do not unnecessarily rebuild the complete backend.

## 4. PERMANENT V6 PRODUCT VISION

CityBrain V6 will consist of four simple applications:

1. Citizen emergency-reporting application.
2. Ambulance navigation application.
3. Hospital emergency-coordination application.
4. CityBrain AI control centre.

All four applications must share authoritative mission state.

The main intelligence belongs inside the backend, not in user-facing configuration panels.

The primary objective is to minimize simulated time from accident reporting to appropriate medical care.

This is not merely a shortest-distance routing project.

The coordinated system must consider:

- Ambulance response time.
- Traffic conditions.
- Incident location.
- Patient count.
- Crew-reported injuries.
- Required hospital capabilities.
- Available hospital resources.
- Hospital acceptance and reservations.
- Road reachability.
- Predicted intersection delays.
- Emergency traffic priority.
- Dynamic route recalculation.
- Safe signal restoration.
- Background traffic disruption.

## 5. GOOGLE MAPS-INSPIRED PRODUCT DESIGN

Study the interaction principles demonstrated by:

https://www.google.com/maps/@12.8387424,80.1540219,15z

Google Maps navigation documentation:
https://support.google.com/maps/answer/3273406

Google Maps route-selection documentation:
https://support.google.com/maps/answer/144339

Study:

- Full-screen interactive map.
- Natural map movement.
- Location selection.
- Current-location button.
- Contextual bottom sheets.
- Route highlighting.
- Minimal controls.
- Navigation direction banners.
- ETA and distance presentation.
- Automatic camera following.
- Recenter behavior.
- Destination markers.
- Route-change notifications.

Do not copy Google's proprietary source code, branding, map assets or restricted geographical data.

Do not scrape Google Maps.

Use an original CityBrain design with comparable usability.

Investigate MapLibre GL JS as the primary map frontend:

https://maplibre.org/maplibre-gl-js/docs/

https://maplibre.org/maplibre-gl-js/docs/examples/

https://maplibre.org/maplibre-gl-js/docs/examples/add-a-geojson-line/

https://maplibre.org/maplibre-gl-js/docs/examples/animate-a-point-along-a-route/

https://maplibre.org/maplibre-gl-js/docs/examples/fit-to-the-bounds-of-a-linestring/

Use appropriately licensed geographical data with proper attribution.

OpenStreetMap licensing:
https://www.openstreetmap.org/copyright

Tile usage policy:
https://operations.osmfoundation.org/policies/tiles/

Prefer retained or locally prepared map assets for reliable offline testing.

If MapLibre is adopted, ensure the map remains aligned with the actual routing and SUMO geometry.

Do not introduce an external paid maps dependency without authorization.

## 6. STRICT UI SIMPLICITY REQUIREMENTS

The new applications must not resemble engineering dashboards.

Remove from the primary interfaces:

- Authentication forms.
- Access-token entry.
- Manual latitude and longitude fields.
- Directed-road IDs.
- Routing-weight configuration.
- Raw JSON.
- Manual ambulance ranking.
- Manual operator assignment forms.
- Repeated route approval forms.
- Manual refresh buttons.
- Agent configuration panels.
- Signal phase configuration.
- Simulation parameters.
- Developer diagnostics.
- Large technical status tables.
- Unnecessary history and settings panels.

Do not simply collapse all the existing V5 panels and call it a redesign.

Build the appropriate contextual interaction for each role.

Every visible control must have a clear purpose for the intended user.

The default interface should show only what the user needs at that moment.

Developer diagnostics must remain separate from ordinary application screens.

## 7. AUTHENTICATION-FREE LOCAL TEST EXPERIENCE

The user explicitly wants authentication removed from the current prototype's user experience.

Implement a separate, explicitly selected local TEST mode that allows direct entry into the four demonstration applications without login or token-entry screens.

This mode must:

- Bind only to localhost.
- Use disposable synthetic data.
- Prevent real-world emergency actions.
- Preserve request validation and state-machine safety.
- Prevent accidental public deployment.
- Keep existing authenticated V5 behavior intact.
- Preserve a clear architecture for restoring authorization later.
- Contain no real patient information.

Do not disable security globally or remove existing authentication protections from V5.

No-auth TEST mode is not authorized for public or shared-network deployment.

## 8. COMPLETE TARGET WORKFLOW

The final V6 application must support the following coordinated journey.

### Stage 1 — Incident reporting

A citizen opens the application.

The citizen uses their current location with explicit permission or chooses a location directly on the map.

The citizen confirms the location and presses Report Accident.

CityBrain creates an incident and begins ambulance selection automatically.

### Stage 2 — Ambulance dispatch

CityBrain identifies an eligible available ambulance based on estimated response time, road connectivity and suitability.

The ambulance application receives an immediate emergency-request notification.

The driver can accept or decline.

If accepted, CityBrain assigns the mission transactionally and displays the recommended route automatically.

If declined or timed out, CityBrain evaluates the next eligible ambulance.

### Stage 3 — Navigation to accident

The ambulance follows the selected route.

The route accounts for travel time, congestion, legal connectivity and applicable project algorithms.

Position, route, ETA and remaining distance update automatically.

During SUMO simulation, actual simulator position is authoritative.

No manual coordinate entry should be required for normal simulation.

### Stage 4 — Accident arrival

Detect actual simulated arrival and present the crew with an arrival-confirmation action.

After arrival confirmation, display a contextual injury-assessment sheet.

The assessment is completed by qualified crew while stopped.

### Stage 5 — Injury assessment

Allow natural-language injury observations and quick-selection chips.

Examples:

- Suspected leg fracture.
- Suspected arm fracture.
- Heavy bleeding.
- Head injury.
- Unconsciousness.
- Breathing difficulty.
- Chest injury.
- Multiple injuries.
- Unknown condition.

Include patient count and appropriate crew-confirmed resource requirements.

CityBrain processes the observations into structured proposed hospital capabilities.

### Stage 6 — Hospital selection

The Hospital Agent evaluates suitable facilities using:

- Required treatment capabilities.
- Available staffed beds.
- Available ICU beds where required.
- Functional ventilators where explicitly required.
- Oxygen and respiratory support.
- Relevant specialist availability.
- Imaging.
- Emergency operating-room capability.
- Relevant blood products and supplies.
- Report freshness.
- Reachability.
- Estimated travel time.
- Expected handover delay.

The system excludes facilities that cannot meet hard requirements.

It chooses a suitable available hospital rather than simply the closest hospital.

### Stage 7 — Resource reservation

CityBrain provisionally reserves required resources.

The hospital receives the incident summary, crew-reported injuries, patient count, requested resources and ETA.

For fictional TEST facilities, automatic simulated acceptance may be enabled.

Reservation and capacity changes must be transactional.

Prevent double-booking of beds or equipment.

### Stage 8 — Hospital navigation and green corridor

CityBrain calculates the recommended hospital route.

The ambulance application displays the new navigation journey automatically after destination confirmation.

The simulated Traffic Signal Agent continuously predicts upcoming junction arrivals.

It safely schedules emergency signal priority and queue clearance.

### Stage 9 — Continuous monitoring

CityBrain automatically monitors:

- Ambulance position.
- Mission state.
- Route progress.
- Traffic congestion.
- Road closures.
- Upcoming junctions.
- Signal phases.
- Hospital availability.
- Resource reservation.
- Remaining estimated travel time.
- Communication or simulation failures.

Recalculate decisions when meaningful conditions change.

### Stage 10 — Hospital arrival and completion

Confirm actual simulated arrival and crew handover.

Complete the mission.

Release the ambulance appropriately.

Transition hospital reservations to the correct TEST occupancy/handover state.

Restore all affected simulated traffic signals.

Record actual journey metrics and decision history.

## 9. CITIZEN APPLICATION REQUIREMENTS

Create a minimal map-first interface.

The initial screen should contain:

- CityBrain branding.
- Clearly visible TEST designation.
- Large interactive map.
- Current-location button.
- Map-pin selection.
- Selected-location confirmation.
- One prominent Report Accident button.

The user should not need to enter coordinates, edge IDs, traffic parameters or engineering details.

After reporting, automatically show:

- Emergency request received.
- Ambulance assignment status.
- Ambulance approaching.
- Estimated arrival.
- Simulated ambulance position when available.
- Arrival status.

Use meaningful loading, failure and unavailable states.

Do not claim a successful report until it has been accepted by the backend.

Do not automatically replay uncertain submissions.

Citizen reporting must not require a separate operator to verify a normal synthetic incident before the TEST dispatch workflow begins.

## 10. AMBULANCE APPLICATION REQUIREMENTS

The ambulance application is the flagship CityBrain experience.

When idle, display a simple map and available status.

When assigned an emergency request, immediately show a notification or contextual pop-up:

- New emergency request.
- Accident location.
- Actual calculated distance.
- Estimated response time.
- Accept.
- Decline.

After acceptance, automatically enter navigation mode.

Navigation must prioritize:

- Large interactive map.
- Clearly highlighted route.
- Actual ambulance marker.
- Next approximate maneuver.
- Estimated remaining time.
- Remaining distance.
- Destination.
- Recenter control.
- Orientation.
- Relevant traffic information.
- Contextual route-change notifications.

Use a compact direction banner and bottom sheet.

Do not expose internal road identifiers, ranking forms, coordinates or route-approval controls.

The driver should not need to interact with unrelated panels.

During active navigation, avoid distracting controls.

Approximate geometry-derived guidance must be identified honestly as TEST guidance.

Do not fabricate field-validated turn instructions or genuine traffic observations.

After actual arrival and crew confirmation, automatically present the next relevant assessment screen.

## 11. INJURY AI ARCHITECTURE

Implement the full architecture in a later approved milestone.

Do not use an unrestricted LLM as an autonomous medical decision-maker.

Proposed architecture:

Crew observations
→ NLP extraction
→ Structured injury observations
→ Reviewed TEST capability rules
→ Crew confirmation of required resources
→ Hospital matching.

For the initial prototype, prefer deterministic, explainable rules with lightweight NLP.

The system should understand:

- Injury terms.
- Negation.
- Uncertainty.
- Multiple patients.
- Multiple observed injuries.
- Unknown conditions.

Do not infer that every patient needs a ventilator based on a generic injury description.

Distinguish suspected injuries from confirmed diagnoses.

Flag unclear or unsupported conditions for qualified review.

The AI proposes capability requirements; it does not prescribe treatment.

Any real medical use requires clinically reviewed protocols, qualified oversight and separate authorization.

## 12. HOSPITAL DATABASE AND RESOURCE MODEL

Implement this during the approved hospital milestone.

Create at least three distinct fictional TEST facility profiles at reachable locations within the supported road network.

The profiles should differ in:

- Available beds.
- ICU capacity.
- Functional ventilators.
- Oxygen resources.
- Orthopaedic capability.
- Trauma capability.
- Imaging.
- Relevant specialist capabilities.
- Emergency surgery capability.
- Reported supplies.
- Acceptance status.

Do not represent invented capacity or inventory as real hospital information.

Label every profile as synthetic TEST data.

Support:

- Available resources.
- Reserved resources.
- Occupied resources.
- Resource report freshness.
- Expiry.
- Capacity changes.
- Reservation cancellation.
- Acceptance or rejection.
- Handover.

Use transactional resource accounting.

A hospital with inadequate capability, stale availability, insufficient resources or no valid route must not be recommended simply because it is closer.

## 13. HOSPITAL APPLICATION REQUIREMENTS

The hospital application should have two primary responsibilities:

1. Maintain reported resource availability.
2. Receive and prepare for incoming emergency patients.

Show:

- Available beds.
- Reserved beds.
- Relevant equipment.
- Current capability and acceptance status.
- Incoming emergency notifications.
- Crew-reported injury summary.
- Patient count.
- Requested resources.
- Estimated arrival.
- Current ambulance position on a map.
- Incident location.
- Preparation and handover status.

Use concise readable cards.

Do not expose technical hospital-ranking parameters.

Hospital staff should receive the incoming emergency before the ambulance reaches the facility.

The reported hospital data must update the central Hospital Agent.

## 14. CENTRAL CITYBRAIN AI

Implement a coordinated multi-agent architecture.

Reuse validated existing agents where possible.

The proposed agents are:

### Dispatch Agent

- Evaluate available ambulances.
- Calculate estimated response time.
- Issue a mission offer.
- Process acceptance, decline and timeout.
- Prevent conflicting assignments.

### Routing Agent

- Calculate legal traffic-aware routes.
- Estimate travel time.
- Recalculate when conditions change.
- Preserve route stability.
- Verify actual route execution.

### Traffic Prediction Agent

- Observe traffic and queues.
- Estimate upcoming delays.
- Predict congestion where sufficient data exists.
- Avoid unsupported prediction claims.

### Injury Assessment Agent

- Extract structured crew observations.
- Propose TEST capability requirements.
- Represent uncertainty.
- Request qualified confirmation where needed.

### Hospital Agent

- Evaluate capability and resource constraints.
- Rank suitable reachable facilities.
- Reserve resources transactionally.
- Monitor capacity changes and acceptance.

### Traffic Signal Agent

- Predict simulated junction arrivals.
- Schedule safe priority.
- Monitor actual passage.
- Restore ordinary signal coordination.
- Handle cancellation and failure.

### Monitoring Agent

- Observe mission and simulation state.
- Detect stale information.
- Detect conflicting assignments.
- Raise meaningful alerts.
- Coordinate recovery.

### Central Coordinator

- Resolve interdependent decisions.
- Manage the mission state machine.
- Process time-based events.
- Coordinate the digital twin.
- Publish updates to all applications.

Not every agent requires machine learning.

Use deterministic optimization and explainable state machines when more appropriate.

Do not add AI terminology to ordinary rule-based functionality merely for presentation.

## 15. EVENT-DRIVEN COMMUNICATION

Replace manual dashboard refresh workflows with real-time state updates.

Use WebSockets or an appropriate server-sent event architecture, based on actual compatibility with the existing backend.

The four applications must share authoritative backend state.

Define durable event types such as:

- INCIDENT_REPORTED
- DISPATCH_STARTED
- AMBULANCE_OFFERED
- AMBULANCE_ACCEPTED
- AMBULANCE_DECLINED
- OFFER_EXPIRED
- ROUTE_ASSIGNED
- POSITION_UPDATED
- TRAFFIC_CHANGED
- ROUTE_RECALCULATED
- INCIDENT_ARRIVAL_DETECTED
- INCIDENT_ARRIVAL_CONFIRMED
- ASSESSMENT_SUBMITTED
- HOSPITAL_SELECTED
- RESOURCES_RESERVED
- HOSPITAL_NOTIFIED
- HOSPITAL_ACCEPTED
- HOSPITAL_ROUTE_ASSIGNED
- SIGNAL_PRIORITY_REQUESTED
- SIGNAL_PRIORITY_ACTIVE
- JUNCTION_PASSED
- SIGNAL_RESTORED
- HOSPITAL_ARRIVAL_CONFIRMED
- HANDOVER_COMPLETED
- MISSION_COMPLETED
- MISSION_FAILED

Events must have relevant identifiers, versions, timestamps and actual provenance.

Handle duplicate, delayed and out-of-order events.

Maintain a single authoritative mission state.

Reconnect must retrieve current state without replaying completed mutations.

During simulation, the actual SUMO clock should drive vehicle and signal events.

## 16. ROUTING INTELLIGENCE

Reuse the existing CityBrain routing and dynamic recalculation research.

The shortest-distance path is not necessarily the fastest or most suitable route.

Evaluate:

- Segment travel time.
- Traffic congestion.
- Intersection delay.
- Road accessibility.
- One-way restrictions.
- Legal movements.
- Dynamic closures.
- Route stability.
- Simulated priority benefits where actually supported.

A proposed route-cost structure is:

C(edge, time) = travel time + junction delay + applicable time-equivalent penalties.

Avoid double-counting congestion already incorporated in segment travel time.

Exclude prohibited and closed edges.

Preserve existing validated route-recalculation guards.

Do not automatically recalculate for insignificant changes.

Show actual route geometry, ETA and distance in the navigation application.

Do not fabricate routes or geographical information.

## 17. SUMO DIGITAL TWIN INTEGRATION

This is a mandatory architectural direction for V6.

The ambulance displayed in the application should be the actual simulated vehicle moving through the running SUMO network.

Do not simulate normal movement by manually editing coordinates.

Do not use a prerecorded animation as proof of actual live simulation integration.

Create a common mapping between:

- SUMO network coordinates.
- Geographic coordinates.
- Road edges.
- Map geometry.
- Ambulance position.
- Route.
- Signalized intersections.

Ensure all applications observe the same actual simulation state and clock.

Reuse existing TraCI integration and route-execution safeguards where appropriate.

Official documentation:

https://sumo.dlr.de/docs/

https://sumo.dlr.de/docs/Simulation/Emergency.html

https://sumo.dlr.de/docs/TraCI/

https://sumo.dlr.de/docs/TraCI/Interfacing_TraCI_from_Python.html

Maintain an owned disposable simulator instance.

Preserve all original research networks and experiments.

## 18. PREDICTIVE GREEN CORRIDOR — FUTURE APPROVED MILESTONE

The green corridor is one of the main research contributions.

The objective is to minimize simulated ambulance stopping time while maintaining safe traffic movements and limiting additional ordinary traffic delays.

Do not promise that the ambulance will never stop under every condition.

The controller must operate exclusively on owned SUMO simulation instances.

Never connect to physical traffic signals.

Reuse the existing tested emergency-priority controller where suitable.

Before enabling a new simulated network, review its actual movement, conflict, clearance, passage and restoration contracts.

The simulated controller must account for:

- Actual incoming and outgoing ambulance movements.
- Compatible and conflicting movements.
- Existing phase timing.
- Required minimum green.
- Safe yellow and all-red transitions.
- Pedestrian and vehicle conflict constraints represented in the simulation.
- Queues ahead of the ambulance.
- Downstream road occupancy.
- Predicted arrival at upcoming intersections.
- Multiple simultaneous emergency vehicles.
- Cancellation.
- Vehicle disappearance.
- Communication failure.
- Actual verified passage.
- Safe restoration.

Coordinate upcoming junctions as a moving emergency corridor.

Do not keep the entire city in emergency-priority mode.

After the ambulance passes a junction, restore ordinary simulated operation using the reviewed safety contract and actual read-back.

Maintain truthful failure states.

If safe priority cannot be granted, the ambulance may need to wait or use a different route.

Use actual simulation evidence rather than manufactured performance metrics.

## 19. CITY CONTROL CENTRE

The control centre is a monitoring and exception-management application.

It must not require the operator to execute every normal mission action.

The main screen should contain:

- Large live map.
- Active incidents.
- Moving ambulances.
- Selected hospital destinations.
- Active navigation routes.
- Relevant simulated traffic signals.
- Current emergency corridors.
- A concise AI decision feed.
- Essential failure or intervention alerts.

Example event explanations:

Ambulance selected based on estimated response time.

Hospital excluded because reported capacity is insufficient.

Suitable hospital provisionally reserved.

Upcoming simulated junction priority scheduled.

Ambulance passage confirmed.

Junction restored to normal operation.

Technical debugging and research controls should exist separately, not in the primary control centre.

## 20. TECHNICAL ARCHITECTURE

Evaluate the simplest reliable architecture.

Preferred direction:

- MapLibre GL JS for interactive map presentation.
- Licensed OpenStreetMap-derived geographical data.
- Existing Python routing and agent implementation.
- Reusable existing backend, or FastAPI if justified.
- Event-driven communication.
- SQLite for local TEST state.
- Existing SUMO and TraCI integration.
- Lightweight deterministic NLP for initial injury extraction.
- Responsive web application.
- PWA readiness later.

React and TypeScript may be adopted if they produce a genuinely maintainable frontend.

Do not initiate an unnecessary technology migration.

Document why each major architectural decision is made.

The architecture must be simple enough for the user to run locally on their Apple Silicon MacBook.

## 21. RESEARCH FOUNDATION

Create a concise literature-to-implementation traceability document.

Study and reference:

### Integrated ambulance coordination

Transportation 4.0 planning in emergency medical services considering real-time ambulance two-phase assignment-routing and mission change.

https://www.nature.com/articles/s41598-026-56495-5

### Queue-aware emergency priority

An emergency vehicle traffic signal preemption system considering queue spillbacks along routes and negative impacts on non-priority traffic.

https://doi.org/10.1049/itr2.12518

Queue discharge-based emergency vehicle traffic signal preemption.

https://www.sciencedirect.com/science/article/pii/S240589632032629X

### Multi-agent traffic management

https://doi.org/10.1186/s12544-018-0317-5

### Trauma transfers and hospital suitability

https://pubmed.ncbi.nlm.nih.gov/23960371/

https://pmc.ncbi.nlm.nih.gov/articles/PMC4897990/

https://pmc.ncbi.nlm.nih.gov/articles/PMC4613414/

https://pubmed.ncbi.nlm.nih.gov/26313071/

### Injury assessment and destination requirements

https://doi.org/10.1097/TA.0000000000003627

### Indian emergency-service framework

https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2279073&lang=2&reg=48

https://www.cag.gov.in/en/audit-report/details/121067

https://nhm.tn.gov.in/about-taei/

https://112.gov.in/

Verify source availability and distinguish actual reviewed findings from abstracts or inaccessible full texts.

Do not claim research novelty without comparing relevant existing work.

The proposed research contribution is coordinated optimization of dispatch, hospital suitability, reservation, dynamic routing and predictive simulated traffic priority.

## 22. FINAL RESEARCH EVALUATION PLAN

Preserve the existing research evidence.

For later approved V6 experiments, compare:

Baseline A:
Shortest-distance routing and normal traffic signals.

Baseline B:
Traffic-aware routing.

Baseline C:
Traffic-aware routing with simulated emergency signal priority.

Baseline D:
Traffic-aware routing and resource-aware hospital selection.

Proposed CityBrain V6:
Integrated dispatch, dynamic routing, hospital matching, resource reservation and predictive simulated signal coordination.

Use matched starting conditions, demand, accident scenarios, available resources and random seeds.

Measure:

- Incident-to-dispatch delay.
- Ambulance response time.
- Incident-to-appropriate-hospital time.
- Total travel time.
- Ambulance stopped time.
- Route distance.
- Avoided unsuitable-facility selections.
- Resource reservation conflicts.
- Background traffic delay.
- Signal conflict violations.
- Restoration success.
- Decision latency.
- Failure recovery.

Do not infer actual lives saved from simulated travel-time improvements.

Do not overwrite or regenerate historical research evidence.

## 23. ADDITIONAL FEATURES — LATER, NOT NOW

Record these in the roadmap:

Essential:

- Ambulance fallback dispatch.
- Hospital resource reservation.
- Automatic route fallback.
- Predictive queue clearance.
- Failure recovery.

High priority after the basic journey works:

- Multiple simultaneous incidents.
- Conflicting ambulance priority.
- Hospital handover measurement.
- Dynamic hospital availability.

Future research extensions:

- Predictive ambulance positioning.
- Accident hotspot analysis.
- Camera-based incident detection.
- Tamil, Hindi and English voice interaction.
- Roadside motorist alerts.
- Arduino miniature traffic-signal demonstration.
- Advanced congestion forecasting.

Do not implement unrelated optional features in the first milestone.

## 24. CREATE THE PERMANENT V6 ROADMAP

Create:

- docs/V6_PRODUCT_VISION.md
- docs/V6_ARCHITECTURE.md
- docs/V6_ROADMAP.md
- docs/V6_PROGRESS.md
- docs/V6_RESEARCH_TRACEABILITY.md

Update branch-specific development instructions so the new V6 branch follows the approved V6 product vision.

Preserve the original V5 instructions and history on the V5 branch.

Keep documents concise and practical.

Every milestone must have:

- User-facing objective.
- Required behavior.
- Acceptance criteria.
- Dependencies.
- Implementation status.
- Actual evidence.
- Remaining gaps.
- Exact next checkpoint.

The roadmap must prevent future Codex sessions from reverting to the old dashboard-oriented development direction.

## 25. CURRENT SESSION AUTHORIZATION — FIRST WORKING MILESTONE ONLY

Although the entire product vision has been defined above, this session is authorized to implement only the first coherent vertical slice.

Do not attempt all V6 phases simultaneously.

Implement:

### A. Foundation

- Safe V6 branch creation or resume.
- Existing implementation audit.
- Necessary architecture decisions.
- Durable V6 roadmap.
- Local TEST-only no-login entry mode.

### B. Citizen reporting

- Actual interactive map.
- Current-location selection with permission.
- Manual map-pin selection.
- Location confirmation.
- Report Accident.
- Actual backend incident creation.
- Live reporting status.

### C. Ambulance dispatch

- At least two synthetic available ambulance resources.
- Automatic eligible ambulance selection.
- Real-time emergency notification.
- Accept or decline.
- Offer expiry and fallback dispatch.
- Transactional mission acceptance.

### D. Ambulance navigation

- Actual calculated traffic-aware route.
- Map-first navigation screen.
- Moving ambulance marker.
- Next approximate maneuver where supported.
- ETA.
- Remaining distance.
- Destination.
- Recenter.
- No manual route approval or coordinate-entry workflow.

### E. Actual SUMO movement

- Start an owned disposable SUMO simulation.
- Insert or select an appropriate simulated ambulance.
- Apply the actual validated route.
- Observe actual movement and route read-back.
- Publish simulated position to the citizen and ambulance applications.
- Use a common simulation clock.
- Detect arrival from actual simulation evidence.
- Present arrival confirmation.

If the full geographical SUMO integration is not yet possible, use a clearly labeled bounded compatible simulation scenario first.

Do not misrepresent synthetic geometry as actual Chennai streets.

Do not replace simulator movement with a fabricated browser animation.

Do not enable new signal-priority behavior in this milestone.

## 26. MANDATORY FIRST-MILESTONE ACCEPTANCE

The following sequence must actually work:

1. Launch CityBrain with one documented command.
2. Open the citizen application without login in isolated local TEST mode.
3. Open the ambulance application without login.
4. Citizen selects a supported map location.
5. Citizen confirms and reports the accident.
6. Backend creates the incident.
7. CityBrain automatically chooses an available ambulance.
8. Ambulance receives a notification without manually refreshing.
9. Driver presses Accept & Navigate.
10. The actual route appears.
11. A running SUMO ambulance follows that route.
12. Citizen sees the updated ambulance status and position.
13. Ambulance sees actual position, remaining route and ETA.
14. Arrival is detected through simulator evidence.
15. Crew can confirm arrival.

Test the decline and timeout fallback.

Test unsupported locations and unavailable routes.

Test duplicate report and acceptance protection.

Test reconnect and simulator failure recovery.

If any mandatory step is not working, report the milestone as PARTIAL.

Do not declare success because individual components pass isolated unit tests.

## 27. VISUAL ACCEPTANCE

The user explicitly rejected the previous V5 interface.

Therefore, inspect the actual new interface.

Capture meaningful screenshots of:

- Citizen map before reporting.
- Selected accident location.
- Citizen tracking after submission.
- Ambulance notification.
- Active navigation.
- Actual route and moving simulated ambulance.
- Arrival state.

Inspect mobile and desktop layouts.

Check:

- Map occupies most of the usable screen.
- Controls are minimal.
- Primary actions are obvious.
- No unnecessary technical parameters.
- No raw JSON.
- No authentication UI in local TEST mode.
- No horizontal overflow.
- No obstructive panels.
- Readable navigation information.
- Appropriate touch targets.

Produce a short actual application walkthrough recording or sequential screenshot evidence if the environment supports it.

Do not use mockups as implementation evidence.

Do not repeat the previous pattern of generating large screenshot counts without improving usability.

## 28. LOCAL USER TESTING REQUIREMENT

The user must personally test the new milestone before later phases begin.

Prepare exact instructions for the user's Apple Silicon MacBook.

Provide:

- Correct V6 branch.
- Clone or safe checkout command.
- Required dependencies.
- SUMO and TraCI requirements.
- One-command application startup.
- Citizen application URL.
- Ambulance application URL.
- Exact supported TEST accident location.
- Expected notification behavior.
- Expected simulated navigation behavior.
- Clean shutdown.

Do not invent Cloud preview URLs or unsupported tunnel commands.

If local or private interactive access cannot be verified, disclose this explicitly.

Never claim macOS execution unless actually tested.

Prioritize a usable local demonstration rather than further inaccessible Cloud-only interfaces.

## 29. DEVELOPMENT EXECUTION RULES

Complete actual implementation.

Do not stop after drafting an architecture document.

Work through the first milestone as coherent increments.

For each increment:

- Inspect existing implementation.
- Make the necessary changes.
- Run focused meaningful checks.
- Review actual application behavior.
- Fix reproduced defects.
- Update V6_PROGRESS.md.
- Commit independently.
- Push to the V6 development branch.
- Verify the remote SHA.

Preserve the correct GitHub contribution identity where verified.

Do not purchase credits.

Do not repeatedly retry unchanged external blockers.

Do not inflate commit counts or test counts unnecessarily.

## 30. PRESERVATION AND SAFETY

Preserve:

- Existing V5 branch.
- Original CityBrain Core and validated algorithms.
- Existing research networks.
- Original 180 research trials.
- Separate V3.1 research.
- Existing historical integrity validator.
- Teammate contributions.
- Useful safety and concurrency invariants.

Known historical-integrity baseline:

2,172 expected files.
24 retained files.
2,148 missing files.

Do not regenerate missing research files or hide the known failure.

Keep genuine HERE traffic requests disabled unless separately authorized.

No unauthorized paid APIs.

No real emergency dispatch.

No physical traffic-signal control.

No real patient-identifying information.

No public authentication-free deployment.

## 31. USER APPROVAL GATE

Once the first working milestone is implemented and verified, stop adding new features.

Publish the checkpoint.

Provide the local testing procedure.

Wait for the user's explicit evaluation and approval before implementing:

- Full injury AI.
- Hospital resource matching.
- Hospital reservations.
- Hospital dashboard.
- Integrated predictive green corridor.
- Complete AI control centre.
- New research experiments.
- Optional features.

This is essential.

Do not repeat the V5 mistake of completing numerous technical milestones without confirming the user's satisfaction with the basic application.

## 32. FINAL SESSION REPORT

Provide:

1. Actual starting V5 SHA.
2. New V6 branch and remote SHA.
3. Reused components.
4. Replaced components.
5. Actual architecture decisions.
6. Implemented user-facing functionality.
7. Actual citizen screenshots.
8. Actual ambulance notification screenshots.
9. Actual navigation screenshots.
10. Evidence of live SUMO movement.
11. Event-driven communication results.
12. Actual test results.
13. Current defects.
14. Local startup instructions.
15. Exact URLs.
16. Known limitations.
17. First-milestone acceptance status.
18. Proposed next approved milestone.

Classify the first milestone as VERIFIED, PARTIAL or BLOCKED.

Do not claim completion without the mandatory end-to-end workflow.

Begin actual V6 implementation now.

Prioritize the working citizen-to-ambulance navigation experience above everything else.