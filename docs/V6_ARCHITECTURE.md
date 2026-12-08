# V6 first-slice architecture / reuse audit

| Component | Decision | Boundary |
| --- | --- | --- |
| Core/TraCI interface/RouteExecutor/validated planner/scorer/validator | REUSE_UNCHANGED / REUSE_WITH_ADAPTER | Original research path untouched; V6 adapter reuses legal PilotGraph/scorer/validator and exact route read-back, fail-safe disappearance/teleport semantics |
| Ambulance/Traffic/Hospital/Police/Signal agents | REUSE_WITH_ADAPTER | Existing contracts explain advisory logic; first dispatch adds transactional response-time offer selection; no ML label on deterministic ranking |
| Pilot781/expanded4672/Chennai OSM/SUMO | REUSE_UNCHANGED | First slice uses retained actual geographical pilot subset for routes and full compatible SUMO network read-only; expanded opt-in integration later if needed; map extent never implies coverage |
| V5 HTTP/auth/mission/resource/traffic/guidance | REUSE_WITH_ADAPTER / EXTEND | Separate V6 entry, state/event/offer adapter; preserve authenticated V5 unchanged. Reuse conservative snaps/legal weighted paths, offline costs and approximate direction helpers |
| V5 dashboard | REPLACE_FRONTEND | Dedicated full-map role pages, contextual actions only; no token/coordinates/IDs/approval/ranking/refresh forms |
| Priority controller/recordings | REUSE_UNCHANGED / LEGACY_RESEARCH_ONLY | No signal writes or recording-as-live in slice1; later networks need separate reviewed contracts |
| Existing180/V3.1 experiments | LEGACY_RESEARCH_ONLY | No regeneration, edits or new research experiment execution |

Use Python stdlib HTTP + SSE (compatible with existing HTTP stack), SQLite transactions/durable monotonic event IDs and versioned state, one owned TraCI worker/clock. No FastAPI/React migration necessary. All mutation decisions serialized transactionally; command IDs prevent duplicate effects; late accept tied to exact pending offer. Expiry/fallback driven by actual SUMO clock. Event stream reconnect sends authoritative snapshot/version, never replays mutations. Browser ignores obsolete versions and pauses writes on disconnect/unknown outcome. No credentials/storage in this local-only mode.

Owned SUMO uses retained network, generated demand only in disposable directory, passenger-access proxy matching PilotGraph, route insertion/read-back and real geographical position conversion. No real-world executor or signal intervention. Staged resource positions are explicitly synthetic; only measured moving poses are ACTUAL_SUMO. Arrival requires SUMO arrived event (teleport/disappearance is failure), then explicit crew confirmation. Terminal simulator failure freezes decisions/steps, exposes actionable restart, no false restoration or automatic reconnect to another simulation.

MapLibre is investigated as an offline GeoJSON renderer with retained roads, no paid tiles/glyphs/network dependency. Keep an interactive SVG fallback if WebGL is unavailable; retain original OSM attribution/licensing. Do not scrape Google Maps or copy assets. User-approved references and access levels are recorded in V6_RESEARCH_TRACEABILITY.md. No externally hosted no-auth service.
