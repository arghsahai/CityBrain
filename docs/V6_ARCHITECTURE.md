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
