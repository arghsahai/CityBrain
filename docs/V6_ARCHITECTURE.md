**Standing authorization, 18 December 2026.** [Owner instruction](V6_USER_AUTHORIZATION_20261218.md) supersedes all earlier intermediate approval holds below, including the 9 and 15 December scopes. Continue M3, M4 and M5 in sequence with independent verification. Personal testing remains pending. Neither Mac execution nor production readiness is established.

# V6 first-slice architecture / reuse audit

| Component | Decision | Boundary |
| --- | --- | --- |
| Core/TraCI interface/RouteExecutor | LEGACY_RESEARCH_ONLY in M1 / behavior contracts reused with adapter | Original research path preserved and compatibility-tested, not instantiated by M1. New owned-process insertion adapter needs independent route read-back/motion/arrival/failure tests |
| PilotGraph / RouteScorer / PlanValidator / OfflineTraffic / geometry guidance helpers | REUSE_UNCHANGED | Imported directly by V6 for legal directed matching, weighted routing/scoring/validation, offline costs and approximate maneuvers |
| Ambulance/Traffic/Hospital/Police/Signal agents | LEGACY_RESEARCH_ONLY in M1 / later adapter candidates | Inspected, preserved and compatibility-tested; not instantiated as runtime agents in M1. Deterministic transactional coordinator handles first-slice offers; no ML label or complete multi-agent orchestration claim |
| Pilot781/expanded4672/Chennai OSM/SUMO | REUSE_UNCHANGED | First slice uses retained actual geographical pilot subset for routes and full compatible SUMO network read-only; expanded opt-in integration later if needed; map extent never implies coverage |
| V5 HTTP/auth/mission/resource/traffic/guidance | REUSE_WITH_ADAPTER / EXTEND | Separate V6 entry, state/event/offer adapter; preserve authenticated V5 unchanged. Reuse conservative snaps/legal weighted paths, offline costs and approximate direction helpers |
| V5 dashboard | REPLACE_FRONTEND | Dedicated full-map role pages, contextual actions only; no token/coordinates/IDs/approval/ranking/refresh forms |
| Priority controller/recordings | REUSE_UNCHANGED / LEGACY_RESEARCH_ONLY | No signal writes or recording-as-live in slice1; later networks need separate reviewed contracts |
| Existing180/V3.1 experiments | LEGACY_RESEARCH_ONLY | No regeneration, edits or new research experiment execution |

Use Python stdlib HTTP + SSE (compatible with existing HTTP stack), SQLite transactions/durable monotonic event IDs and versioned state, one owned TraCI worker/clock. No FastAPI/React migration necessary. All mutation decisions serialized transactionally; command IDs prevent duplicate effects; late accept tied to exact pending offer. Expiry/fallback driven by actual SUMO clock. Event stream reconnect sends authoritative snapshot/version, never replays mutations. Browser ignores obsolete versions and pauses writes on disconnect/unknown outcome. No credentials/storage in this local-only mode.

Owned SUMO uses retained network, generated demand only in disposable directory, passenger-access proxy matching PilotGraph, route insertion/read-back and real geographical position conversion. No real-world executor or signal intervention. Staged resource positions are explicitly synthetic; only measured moving poses are ACTUAL_SUMO. Arrival requires SUMO arrived event (teleport/disappearance is failure), then explicit crew confirmation. Terminal simulator failure freezes decisions/steps, exposes actionable restart, no false restoration or automatic reconnect to another simulation.

MapLibre 6.21.0 and 5.7.1 were investigated using offline retained GeoJSON. Cloud screenshots showed unacceptable road/DOM-marker alignment; the root cause was not established as a library defect. Neither is shipped. The first slice uses a dedicated interactive SVG Mercator map: roads, routes and actual positions share one projection, with pan/zoom/recenter and no paid tiles/glyphs/network dependency; retain original OSM attribution/licensing. Do not scrape Google Maps or copy assets. User-approved references and access levels are recorded in V6_RESEARCH_TRACEABILITY.md. No externally hosted no-auth service.

## Disposable-session replacement boundary

Each fresh coordinator/database creates a stable opaque `session_id`; event versions are monotonic only inside that identity. HTTP mutations must carry `X-CityBrain-Session` matching the running coordinator, in addition to the existing local TEST/Host/Origin/JSON guards. Missing or stale identity returns409/TEST_SESSION_CHANGED before mutation. This is a version-context fence, not authentication or permission to expose the no-login app.

An established tab receiving a different session identity clears prior report/pin/route/state, closes its stream, increments its async generation and pauses all writes. It presents an explicit Open fresh TEST session action that reloads the page. Late old successes/failures cannot restore the previous view; no report/action is replayed and no old mission restoration is claimed. Lower versions within the same session are still discarded. Reconnecting to the same session continues ordinary authoritative refresh/uncertain-write acknowledgment.

### Touch and device position · 27 December

The map's SVG and pointer coordinates must share the same visible viewport. The task sheet scrolls independently and moves to the side in short landscape layouts. Fit the camera to the measured space around the sheet and controls, including when crew navigation begins. Keep the projection shared by roads, the route and the actual vehicle.

Device position is a one-time, consented input. Reject an out-of-area fix locally, leave the pilot visible and require the user to choose a location. A newer manual choice invalidates a pending device callback. The bounds rectangle alone cannot establish road access. The server still checks each submission against retained directed roads.

### Citizen report recovery and live offers · 26 December

Only the coordinator decides whether to combine two nearby incidents. The report response echoes the submitted command separately from the original mission command. An event can confirm an exact original command. To recover a combined report, the citizen state read supplies the pending command in the `X-CityBrain-Report-Command` header. The coordinator resolves that one binding under its snapshot lock and returns a mission ID or null. The full command map stays server-side. This is a consistency check in the disposable local TEST session. It grants no access privileges.

Within the same session an older read can confirm a permanent binding for the still pending command if the current snapshot contains the mission. It cannot rewind the displayed state. An unconfirmed report stays on the pin screen. After acknowledgment a manual retry uses the same command. Changing the location starts a new submission. No automatic replay.

The focused ambulance selector keeps receiving offers. A panel press can delay a redraw during a click. Cancellation, window blur and page exit release that hold. Native selectors do not acquire it.

### Event subscription recovery · 31 December

The server sends a full snapshot on change and at approximately one-second intervals even with a stationary simulation clock. Both HTTP reads and event messages must have an identity, a nonnegative version and time, a known simulation state, the core collections and the selected workspace resource. An incomplete event suspends actions while keeping the last valid state. It cannot establish a new session. Equal-version heartbeats are valid. Older events cannot renew the connection timer.

A browser may automatically reconnect a dropped stream. A refused subscription may instead close permanently. The client reopens closed subscriptions with a delay doubling from one second up to 15 seconds. Eight seconds without a current event triggers the same recovery. These are browser timers, subject to background-tab throttling. A paused crew cannot accept a stale offer. A fresh event is required to resume after stream failure, and an uncertain write still needs explicit acknowledgment. Session changes, page exit, offline mode and resource switches close the old stream and cancel timers. Recovery never sends a mutation.

### Startup and recovery · 23 December

The map and initial workspace state must load before any commands are available. Each read has an eight-second deadline. Startup failure presents an explicit retry. A follow-up read after a command may time out while the event stream continues. A newer snapshot from the same session remains usable. Otherwise the UI pauses actions until a fresh snapshot arrives. An uncertain command still needs explicit acknowledgment and is never automatically replayed. Page exit invalidates pending callbacks. The [browser checks](V6_PROGRESS.md) cover both intact and damaged acceptance replies.

The idle crew camera frames the selected vehicle once on entry or change of ambulance. Subsequent clock updates retain manual map positioning. Completed trips use the recorded endpoint. A staged starting point is identified separately.

## Authorized bounded M2 —15December2026 IST

Isolated assessment.py supplies small deterministic English TEST rules with explicit negation/uncertainty/contradiction/unsupported-word warnings. Separate patient cards establish association; no pronoun-based multi-patient inference or clinical protocol validation. No ML/LLM/provider request or diagnosis. Chips/text share one observation model. Positive illustrative proposals require explicit editable crew confirmation; one bed per patient is a fictional resource accounting rule, not a care prescription. Ventilators are never inferred.

Coordinator assessment commands require AT_INCIDENT after actual arrival plus crew confirmation, assigned TEST ambulance and per-assessment revision CAS, independent of the ticking simulation version. Edits invalidate confirmed requirements, options and choice. Three fictional graph-validated profiles expose available/reserved/occupied/functionality/source/common-clock expiry. Sum confirmed resource demand across patients, exclude unknown/nonfunctional/insufficient/stale/nonaccepting/unreachable profiles, then reuse unchanged PilotGraph/RouteScorer/PlanValidator/OfflineTraffic legal cost/provenance. Ranking starts at the verified arrived route endpoint. Selection revalidates current eligibility and is advisory only: no resource mutation, hospital acceptance or second-leg route execution.

Default HTTP/SSE tracking and duplicate-report responses omit assessments; crew workspace selector returns only its assigned ambulance's assessment. This is trusted explicit loopback TEST presentation scoping, not authentication against another local caller. Free text is never emitted in event payloads, tracking, URLs or browser storage. Frontend drafts stay page-memory, are cleared at session replacement/navigation and preserve unsent observations on concurrent revisions with explicit reconciliation. Damaged assessment replies use the same uncertain-write acknowledgment fence as M1. No V5/runtime research behavior is changed.

### Crew continuity · 30 December

Changing ambulances retains the roster and session identity while dropping the previous missions, stream and local assessment. The new selection waits for its own snapshot, since the previous selection cannot supply the new crew's transport details. The editor keeps focus during ordinary clock ticks. Revisions, permissions and transport transitions update even a focused editor.

The revision belongs to the rendered action, including when visible observations have not changed. A dropped retained proposal leaves the local draft available after refreshed-state acknowledgment. Only a matching next review consumes the pending proposal. A confirmed request retires the submitting tab's confirmation. Cancelling that hold releases the resources and requires a fresh review. The server remains authoritative for all revisions and reservations.

## M3 hospital transactions and navigation

The primary Crew confirmation requests transport in the same SQLite transaction. The optional M2 preview remains advisory. Legal travel plus a fictional intake estimate (60 s plus 30 s per reserved or occupied bed) orders suitable facilities. Provisional holds expire after 180 simulator seconds or report expiry, whichever comes first. Rejection, closure, lost route or timeout releases once and tries an unattempted match. A crew cancellation returns to review. A new staff report replaces free counts only. Reports and ticket actions use independent revisions, so a repeated or stale decision has no duplicate effect and returns a conflict. No automatic replay.

On a facility switch, the browser closes the old stream, clears its fleet and missions, and waits for the new scoped snapshot while retaining the session fence. An open resource draft stays in memory across reconnect for the same facility and inventory revision only. A newer ledger revision requires fresh review even if quantities and timestamps match. Idle readiness reflects connection, simulator status, report validity, intake and functional free beds. Only the coordinator determines eligibility for a specific request.

The hospital stream is filtered to its selected facility with coded observations only. Selectors are local demo presentation boundaries. The ticket is never sent to citizen tracking. Opt-in simulated acceptance runs after ten seconds. Accepted commitments survive availability expiry. The second SUMO insertion uses the same mission vehicle ID with a distinct route ID and departs at the verified arrived edge/fraction. Endpoint markers are labeled separately from moving poses. Both legs require actual route read-back and arrival. Handover requires preparation and confirmed hospital arrival. It moves reserved units into occupied inventory and releases the ambulance. A route lost or hold expired during acceptance commits the release and any alternative request in the same transaction. The hospital receives HTTP 409 with applied=false. Terminal simulator loss returns provisional requests exactly once without rebooking. Accepted reservations and occupied units remain frozen for inspection until explicit disposable restart. Completed and failed missions no longer send their assessment or ticket to the crew. These local presentation filters do not provide multi-user authentication.

## M4 bounded coordination

[Signal review and read-back contract](V6_SIGNAL_REVIEW.md). The single simulator worker also samples demand and owns priority. The controller never accepts a remote address. Its adapter reuses the isolated SimulationIO implementation. The previous synthetic controller's timing contract cannot be transferred unchanged to this network. Route recalculation uses PilotGraph validation, current fractional start and immediate read-back. Normal and priority runs share the same clock. The Monitor exposes active responses, exceptions, restoration and actual movement indications. Crew shows only relevant approach and navigation information.

The priority controller samples every internal lane before grant and restoration. A zero lane count alone can miss a vehicle whose front has reached the next lane. Any remaining occupancy keeps the signal all red until clearance or the existing terminal deadline. An unexpected simulated pedestrian also stops the worker. Only one junction can receive commands. The second remains under ordinary SUMO control.

## M5 coordination and exceptions

The coordinator serializes report, dispatch, crew review, facility and handover changes. It retries busy-fleet incidents in report order when a resource becomes free, preserving prior exclusions. An unavailable route may be rechecked in Monitor after conditions change. A revision check prevents concurrent rechecks from offering twice. Fresh hospital intake reports can resume unallocated demand without replaying a decline. The browser never infers acceptance or movement. No autonomous medication, clinical decision or admission is modeled.

Responsibilities are deterministic. Coordinator handles dispatch and lifecycle, PilotGraph and demand handle routing and recent traffic costs, assessment handles extraction and eligibility, transport accounts for holds and occupancy, corridor schedules and observes clearance, Simulation steps TraCI and verifies the joint state. Monitor presents exceptions and routes. These components use rules and graph search. No trained models are claimed.
