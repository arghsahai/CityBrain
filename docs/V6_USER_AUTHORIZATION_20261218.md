# CITYBRAIN V6 — COMPLETE AUTONOMOUS DEVELOPMENT AUTHORIZATION
# 18 DECEMBER 2026

## 1. NEW PERMANENT DEVELOPMENT AUTHORIZATION

I, the project owner directing CityBrain V6 development, explicitly
authorize implementation, integration, testing and verification of
ALL remaining CityBrain V6 TEST milestones, including M3, M4 and M5.

Do not stop development to request my personal approval after
completing M1, M2, M3, M4 or M5.

I will personally evaluate the integrated product after development.

My personal testing remains pending, but it is NO LONGER a
prerequisite for continuing authorized V6 TEST development.

This instruction supersedes the previous milestone approval holds
and personal-testing development gates in AGENTS.md, the V6
roadmap, progress documents and earlier instructions.

Record this explicit authorization in a durable document:

docs/V6_USER_AUTHORIZATION_20261218.md

Update AGENTS.md, V6_ROADMAP.md, V6_PROGRESS.md and other active V6
development guidance so subsequent Codex sessions and daily
automations recognize this standing authorization.

Preserve historical instructions and original user requirements.
Clearly annotate that their intermediate development approval
requirements have been superseded by this authorization.

Do not falsely record personal acceptance, native Mac verification
or production readiness.

Continue autonomously until the complete university TEST showcase
is implemented and verified, or a genuine dependency prevents
further productive authorized work.


## 2. ENVIRONMENT AND REPOSITORY

Execute exclusively in:

Cloud environment: CityBrain-V5-Cloud

Published environmentConfigId:
d538ea5a-3390-4357-9f66-77411ac61baa~asenvcfg_9bdaf4a2280881918eeb04239af35dbf

Repository:
https://github.com/arghsahai/CityBrain

Cloud directory:
/workspace/CityBrain

Development branch:
feature/citybrain-v6-intelligent-emergency-navigation

Preferred contribution identity:
krishnaverma2025-byte

Never use my local computer or local worktree.

The V5 environment name is historical. The active product is V6.

Cloud has previously restored an older V5 checkout. Inspect the
actual current checkout, preserve changes, fetch origin and safely
resume the latest V6 branch.

Never reset, discard work, force-push, rewrite history, overwrite
teammate contributions, modify main or change V5.


## 3. RECOVER LATEST PROJECT STATE

Last verified remote checkpoint:
b3fe962e491defd18775963cfce1b937d7b2f894

M2 runtime:
99adf232d530ea04caa3a4695e6563199f9a18a1

M1 recovery fixes:
f497f08b4eb037ee48620eed500b129e2eaec868

Previous validation:
- 46 focused V6 tests passed.
- 745 full-suite tests passed.
- One historical-integrity failure remains.
- Five original browser workflows passed.
- Eight damaged-response scenarios passed.
- Ten legacy compatibility scripts passed.
- Exact clean M2 package execution verified on Linux.

Verify the actual latest state rather than assuming these are
still the newest commits.

Read and inspect:

AGENTS.md
docs/V6_PRODUCT_VISION.md
docs/V6_USER_REQUIREMENTS_20261209.md
docs/V6_ARCHITECTURE.md
docs/V6_ROADMAP.md
docs/V6_PROGRESS.md
docs/V6_LOCAL_TEST.md
docs/V6_M2_PLAN.md
docs/V6_M2_ACCEPTANCE_20261215.md
docs/V6_REVIEW_20261215.md
docs/V6_USER_HANDOFF_20261215.md

Inspect relevant source code, tests, previous evidence, repository
issues, PR feedback and commit comments.

Do not spend another development session merely restoring and
verifying unchanged M2 functionality.

Begin meaningful implementation of the earliest unfinished V6
milestone immediately after establishing the current baseline.


## 4. PERMANENT PRODUCT OBJECTIVE

Build a complete intelligent emergency-response coordination
application with the simplicity of modern navigation applications.

The final product must have four original, map-first interfaces:

1. Citizen emergency reporting and tracking.
2. Ambulance crew navigation and injury assessment.
3. Hospital emergency preparation and resource management.
4. CityBrain intelligent control centre.

All applications must share authoritative backend state.

The backend must automatically coordinate normal operations.
Users should not need to manually rank ambulances, select routing
weights, approve every route or configure traffic signals.

Use existing validated algorithms wherever appropriate.
Do not unnecessarily rewrite working architecture.

Keep engineering diagnostics separate from normal user interfaces.


## 5. MILESTONE M3 — HOSPITAL COORDINATION AND TRANSPORT

Implement and verify the complete hospital workflow.

### Hospital resources

Extend the existing fictional TEST facilities to support:

- General beds and ICU beds.
- Functional ventilators.
- Oxygen resources.
- Treatment capabilities and specialists.
- Imaging and emergency surgery capabilities.
- Relevant supplies.
- Hospital acceptance status.
- Availability timestamps and expiry.

Implement transactional resource accounting with explicit
available, reserved and occupied states.

Prevent double-booking, negative inventory and over-allocation.

Handle simultaneous emergencies and concurrent reservations safely.

### Intelligent hospital allocation

Use crew-confirmed requirements from M2.

Automatically exclude hospitals with:

- Insufficient resources.
- Missing treatment capabilities.
- Stale availability.
- Nonfunctional required equipment.
- Unreachable destinations.
- Inability to accept the incident.

Rank eligible hospitals using legal travel time, traffic costs,
available resources and appropriate handover estimates.

Select the most suitable eligible facility, rather than merely
the geographically closest hospital.

The normal TEST journey should not require an operator to manually
rank or approve the hospital recommendation.

### Reservation and notification

Implement:

- Provisional reservations.
- Hospital notifications.
- Acceptance and rejection.
- Explicitly simulated automatic acceptance where appropriate.
- Reservation expiry.
- Cancellation and safe resource release.
- Alternative hospital selection when a reservation fails.

Make these operations transactional, idempotent and revision-safe.

Do not automatically release genuinely occupied resources just
because an ambulance mission has completed.

### Hospital application

Replace the existing future-stage placeholder with a functional
hospital interface.

Hospital staff must be able to:

- Update reported resources and availability.
- View incoming emergency requests.
- View fictional injury summaries and patient counts.
- Accept or decline requests.
- Track the incoming ambulance.
- View the incident location and estimated arrival.
- Confirm preparation and handover.

Use minimal contextual cards and an interactive map.

### Actual hospital navigation

After destination acceptance, automatically display the second
navigation leg on the ambulance application.

Use actual SUMO and TraCI navigation.

The ambulance must continue from the verified accident location,
not teleport to another arbitrary starting position.

Preserve logical ambulance identity and mission continuity.

Track actual movement, route progress, distance and estimated ETA.

Require actual arrival evidence, crew confirmation and hospital
handover before completing the mission.

Release the ambulance appropriately.

Add comprehensive unit, integration, concurrency, failure,
reconnect, privacy and browser tests.

After M3 is verified, proceed directly to M4 without requesting
my approval.


## 6. MILESTONE M4 — PREDICTIVE EMERGENCY GREEN CORRIDOR

This is a central research contribution of CityBrain.

Implement the emergency corridor exclusively inside the owned
disposable SUMO simulation.

### Actual background traffic

Introduce reproducible background traffic scenarios:

- Normal traffic.
- Moderate congestion.
- Heavy congestion.
- Junction queues.
- Multiple emergency vehicles.

Use actual measured SUMO vehicle positions, road occupancy,
queues and intersection states.

Do not use fabricated traffic observations or browser animations
as proof of simulation behavior.

### Predictive signal coordination

Reuse and extend the existing CityBrain traffic-signal controller
where suitable.

The intelligent coordinator must:

1. Identify the ambulance's current route and actual position.
2. Identify upcoming signalized junctions and intended movements.
3. Estimate ambulance arrival time at each junction.
4. Evaluate existing phases and queued vehicles.
5. Schedule safe priority transitions sufficiently in advance.
6. Verify signal states through actual TraCI read-back.
7. Confirm actual ambulance passage.
8. Restore ordinary coordinated signal operation afterward.

Review the actual simulated network's movement and conflict
contracts before enabling priority.

Account for:

- Minimum green duration.
- Yellow and all-red clearance intervals.
- Conflicting vehicle and represented pedestrian movements.
- Downstream occupancy and queue spillback.
- Turning movements.
- Multiple emergency vehicles and conflicting priorities.
- Route changes.
- Cancellation and vehicle disappearance.
- Communication and simulator failures.
- Safe restoration and prevention of ordinary-traffic starvation.

Do not switch conflicting movements to green simultaneously.

Do not activate every junction or keep the entire city in
emergency-priority mode.

If safe priority cannot be granted, permit the ambulance to wait
or recalculate its route.

The objective is to minimize stopping time, not fabricate a
guarantee that an ambulance will never stop.

Never connect to physical traffic signals or real vehicles.

### Dynamic route recalculation

Integrate actual simulated congestion observations with existing
routing and recalculation algorithms.

Handle meaningful congestion changes, blocked routes, downstream
queues and unavailable movements.

Avoid unstable, excessively frequent rerouting.

Validate every route and verify its actual application in SUMO.

### Visual integration

The ambulance map should show:

- Active route.
- Actual vehicle location.
- Remaining distance and estimated time.
- Approximate next maneuver.
- Relevant upcoming junction priority.
- Meaningful route-change notifications.

The control centre should show:

- Active corridors.
- Current ambulance positions.
- Relevant junction phases.
- Upcoming priority decisions.
- Confirmed passage and restoration.
- Exceptions and failures.

Verify actual phase transitions, movement conflicts, passage and
restoration with deterministic integration tests and measurable
SUMO evidence.

After M4 is verified, proceed directly to M5.


## 7. MILESTONE M5 — COMPLETE INTELLIGENT COORDINATION

Integrate all CityBrain V6 components into a complete coordinated
emergency-management system.

Coordinate the responsibilities of:

- Dispatch Agent.
- Routing Agent.
- Traffic Prediction Agent.
- Injury Assessment Agent.
- Hospital Agent.
- Traffic Signal Agent.
- Monitoring Agent.
- Central Coordinator.

Reuse existing agents when technically appropriate, but use
deterministic optimization and state machines where more reliable.

Do not label ordinary deterministic rules as trained AI models.

The complete workflow must be:

Citizen reports accident
→ automatic ambulance selection
→ ambulance receives request
→ ambulance accepts
→ traffic-aware navigation to accident
→ actual arrival and crew confirmation
→ fictional injury assessment
→ crew-confirmed requirements
→ intelligent hospital selection
→ transactional resource reservation
→ hospital notification and acceptance
→ hospital navigation
→ predictive SUMO green corridor
→ dynamic monitoring and safe rerouting
→ actual hospital arrival
→ confirmed handover
→ mission completion
→ ambulance availability restored
→ affected signals safely restored.

Handle multiple simultaneous missions, unavailable ambulances,
hospital capacity conflicts, rejected hospital requests,
communication failures and interrupted journeys.

Implement a functional monitoring and exception-management
control centre.

Normal coordination decisions should occur automatically.

Human interaction should remain only where genuinely appropriate
to the product, such as reporting an incident, accepting an
ambulance offer, confirming crew observations or recording
hospital handover.

Do not confuse these required in-app actions with requests for
my approval to continue development.


## 8. RESEARCH AND PERFORMANCE EVALUATION

After the integrated workflow is operational, implement reproducible
V6 simulation experiments.

Compare:

Baseline A:
Shortest-distance routing with normal traffic signals.

Baseline B:
Traffic-aware routing.

Baseline C:
Traffic-aware routing with simulated emergency signal priority.

Baseline D:
Traffic-aware routing and resource-aware hospital selection.

Proposed CityBrain V6:
Integrated dispatch, hospital allocation, reservation, dynamic
routing and predictive emergency traffic coordination.

Use matched scenarios, resources, traffic demand, starting
conditions and random seeds.

Measure and report:

- Incident-to-dispatch delay.
- Ambulance response time.
- Time to suitable hospital.
- Total travel time.
- Ambulance stopped time.
- Route distance.
- Unsuitable facility selections.
- Resource reservation conflicts.
- Background traffic delay.
- Signal conflict violations.
- Restoration success.
- Decision latency.
- Failure recovery.

Keep new V6 experiments and evidence separate from historical
research.

Publish actual measured results, reproducible commands, raw
outputs, comparison charts and limitations.

Do not fabricate improvement percentages or claim clinical
benefits, real-world lives saved or research novelty without
supporting evidence.


## 9. PRODUCT QUALITY AND USER EXPERIENCE

Continuously verify and improve all four interfaces.

Requirements:

- Original, modern map-first design.
- Minimal and contextual controls.
- Responsive desktop, tablet and mobile layouts.
- Clear TEST designation.
- Reliable map zoom, pan and recenter.
- Shared real-time state.
- Meaningful notification and failure states.
- Readable directions, distance and estimated time.
- Accessible controls.
- No raw JSON, road IDs, manual coordinate forms or agent
  configuration in ordinary user views.

Preserve the working M1 and M2 experience.

Do not measure completion solely by the number of passing tests.

Inspect actual rendered screenshots and complete browser journeys.

Fix usability defects, broken controls, inconsistent layouts
and unnecessary interface complexity.


## 10. AUTONOMOUS DEVELOPMENT LOOP

For every coherent development increment:

1. Fetch and inspect the current repository.
2. Read the persistent V6 checkpoint and review findings.
3. Select the highest-priority unfinished actionable requirement.
4. Create or update its implementation plan.
5. Implement the actual functionality.
6. Add meaningful regression tests.
7. Run relevant tests and inspect actual behavior.
8. Fix reproduced failures.
9. Update roadmap, progress and acceptance documents.
10. Commit verified work.
11. Push only to the authorized V6 feature branch.
12. Independently verify the remote commit.
13. Continue to the next unblocked requirement.

Do not stop simply because:

- A milestone has been completed.
- My personal testing is pending.
- Native Mac testing is pending.
- Private Cloud preview is unavailable.
- The historical-integrity failure remains unchanged.
- A previous checkpoint contains an obsolete approval gate.
- No new GitHub feedback has appeared.
- An existing application has passed its tests.

Where one feature is blocked, continue other independent work.

If execution time or context limits are approaching, save a
durable checkpoint describing exactly what is complete, partial,
blocked and next.

Future manual and scheduled Codex sessions must resume from
that checkpoint instead of repeatedly auditing completed work.

Continue across as many available sessions as necessary.


## 11. QUALITY, SECURITY AND SAFETY BOUNDARIES

The authorization covers the university TEST prototype only.

It does not authorize:

- Real emergency dispatch.
- Real patient information.
- Autonomous medical diagnosis or treatment.
- Physical traffic-signal control.
- Public deployment of the no-login TEST interface.
- Unauthorized paid APIs or service purchases.
- Access-control bypasses.
- Credential exposure.
- Changes to main, V5 or teammate contributions.
- Destructive Git operations.
- Unapproved changes to published Cloud configuration.

Preserve loopback binding, Host/Origin/JSON validation,
disposable synthetic state and session-context safeguards.

Preserve historical research evidence exactly.

The known integrity baseline is:

2,172 expected files.
24 present.
2,148 missing.

Do not regenerate, extract, fabricate, conceal, skip or mark
expected-failure on historical evidence to obtain a green suite.

Report this failure transparently.

Do not treat this unchanged unrelated baseline as a reason to
stop all productive V6 development.


## 12. COORDINATION WITH DAILY AUTOMATIONS

The existing 6:30 AM Autonomous Development task and 12:30 PM
Independent Review & Project Manager task must coordinate using
GitHub and persistent V6 documents.

Persist the new standing authorization in the repository so
future scheduled sessions do not stop at obsolete approval gates.

Use stable finding IDs, implementation status, test evidence,
commit references and actionable next tasks.

Address independently identified reproducible defects.

Do not create duplicate automations or modify their schedules,
configuration or roles during this development session.


## 13. FINAL DELIVERY REQUIREMENTS

When the complete V6 TEST showcase is ready, deliver:

1. Complete application on the existing V6 feature branch.
2. Verified final remote commit.
3. Working citizen, ambulance, hospital and control interfaces.
4. Actual integrated SUMO emergency-response journey.
5. Comprehensive regression and acceptance evidence.
6. Research comparison results and limitations.
7. Exact clean downloadable source ZIP.
8. Package manifest and SHA-256 checksum.
9. One-command startup for local TEST use.
10. Apple Silicon Mac setup guide.
11. Complete four-interface walkthrough.
12. Updated architecture and implementation documentation.
13. Screenshots of the actual working application.
14. Known limitations and remaining production-readiness gates.

Build the final package from the clean committed revision.

Extract it into a fresh directory, install its documented
dependencies and verify actual execution before claiming that
the downloadable release is tested.

Keep the existing supported launcher:

bash Start-CityBrain-V6.command

Maintain the explicit local TEST entry and, where compatible:

http://127.0.0.1:8786/citizen
http://127.0.0.1:8786/crew
http://127.0.0.1:8786/hospital
http://127.0.0.1:8786/control

Do not claim native Mac execution or private Cloud preview
verification unless those checks were actually performed.


## 14. WHEN TO STOP

Do not stop for intermediate personal approval.

Stop only when:

A. The complete authorized CityBrain V6 TEST scope has been
   implemented and verified; or

B. A genuine external blocker prevents all remaining productive
   authorized work; or

C. The current execution limit is reached, after saving a
   complete durable continuation checkpoint.

Do not hide incomplete work or weaken acceptance criteria to
declare completion.

If Cloud is unavailable, report that blocker without using my
local system.

START NOW.

Record this standing authorization, safely recover the latest
V6 branch, inspect the actual implementation and begin the
earliest unfinished milestone.

Continue development autonomously.