# Current V5 TEST walkthrough

Updated 4 December 2026. Use the published CityBrain-V5-Cloud checkout and restored venv. All actions below are TEST/manual; no real dispatch, admission, validated entrance, field ETA or physical signal control. Genuine HERE stays disabled. Current verification/limits: [daily report](V5_DAILY_20261204.md), [roadmap](V5_ROADMAP.md).

## Disposable setup and private sign-in

Provision distinct `CITYBRAIN_OPERATOR_TOKEN`, `CITYBRAIN_HOSPITAL_TOKEN` and the matching `CITYBRAIN_HOSPITAL_ID` through the private Cloud session environment, using the existing [setup contract](V4_LIVE_DATA_SETUP.md). Never echo credentials or place them in URLs, source, screenshots or reports. Decline browser password saving. Credentials are not supplied by a public role selector.

```sh
cd /workspace/CityBrain
export PATH="/workspace/CityBrain/venv/bin:$PATH"
V5_TEST_DIR="$(mktemp -d /tmp/citybrain-v5-test.XXXXXX)"
venv/bin/python -m citybrain.live --mode live --database "$V5_TEST_DIR/state.sqlite" --port 8784
```

The server is loopback-only. Use an approved private Cloud connection; do not publish or change bind/Host/Origin policy. An authenticated preview is environment-dependent; this command alone does not create a preview. No SUMO process or genuine provider is started in live mode. Use a fresh disposable database for a new scenario; reuse the path only to test restart persistence.

Open `/control?fallback=1` first, then separate `/citizen?fallback=1`, `/crew?fallback=1` and `/hospital?fallback=1` tabs. Sign in through each workspace's Access token field. The operator issues a scoped `TEST-CREW-*` credential for a registered TEST ambulance; transfer it privately, then clear the issued field. Use the facility-scoped credential only on the hospital workspace. Logout/reload clears credentials; reconnect only reauthenticates a credential retained in the same tab, never starts location sharing automatically.

For repeatable manual road inputs, use the pilot route in `simulation/chennai/network/metadata.json` as resolved by `citybrain.chennai.network.PILOT`. The executable browser walkthroughs use `route[0]` at fraction 0.5 for initial fleet position and `route[10]` for the incident. Current directed road IDs and coordinates can be read without creating data or credentials:

```sh
venv/bin/python - <<'PY'
import json
from citybrain.chennai.network import PILOT
from citybrain.live.service import LiveService
s=LiveService()
try:
    route=next(iter(json.loads((PILOT/'network/metadata.json').read_text())['routes'].values()))
    print({'ambulance_edge':route[0], 'ambulance_coordinates':s.graph.point_at(route[0],.5),
           'incident_edge':route[10], 'incident_coordinates':s.graph.point_at(route[10],.5),
           'hospital_id':s.directory[0]['id']})
finally:
    s.store.close()
PY
```

Only public TEST road/facility metadata is printed. Confirm a directed edge explicitly if matching is ambiguous; never treat the city overview outside the dashed pilot as routable.

## Both legs and recovery

1. **Control:** register available `TEST-1` and optionally `TEST-2` using explicit manual coordinates/directed edge. Enroll the scoped crew alias and share its credential privately.
2. **Hospital:** report TEST accepting state, beds and the capabilities needed by the planned crew assessment. Unknown/stale information is unavailable; general accepting status is not individual acceptance.
3. **Citizen:** select a manual incident pin/coordinates, choose type and explicitly confirm TEST location before reporting. Optional one-shot device selection requires consent; cancel/manual edits invalidate late results. It never submits a report. Edits clear the confirmation checkbox.
4. Keep the private receipt separately. Check/Enter reads recorded status/time only; Forget removes it from this tab. Sign-in/logout clears it, so shared-page users must re-enter their private copy. Failed/expired reads show no stale timeline, and retry never resubmits the report.
5. **Control:** verify, rank reachable resources and explicitly assign. A conflicting choice reloads current state and requires a new human decision.
6. **Crew:** request an incident route. **Control:** review and approve the exact current route. **Crew:** start the approved leg. A changed route requires a new approval.
7. Progress with explicit MANUAL_TEST coordinate/edge updates while parked. The keyboard link from guidance reaches the shared coordinate editor; its return link reaches guidance again. Update position using the mission control. Move to the route's final road-level endpoint and explicitly confirm arrival; ETA is never arrival.
8. Enter a qualified structured TEST assessment, including transport requirement/capabilities. Rank suitable fresh facilities, select one and request transport. **Hospital:** review the specific request, attest qualification and explicitly accept/decline. Incoming-card updates preserve focused request/history; expired/accepted cards cannot retain an actionable stale decision.
9. **Crew:** wait for per-mission acceptance, confirm that facility, request the hospital leg. **Control:** review/approve; **crew:** start. Repeat manual progression and explicit final arrival to complete and release the owned TEST resource. Acceptance is not clinical admission. Refresh/re-request expired offers rather than treating old capacity as fresh.
10. A lost action response is uncertain: reload authoritative state before repeating anything. The app never replays the write. An outage clears privileged views and stops sharing. Missing retained references block navigation; ask the operator to cancel/recover. Orphan cleanup leaves availability false and preserves the old position timestamp until a fresh manual update.

## Controlled offline disruption

In control, use the SYNTHETIC_TEST traffic panel on an upcoming edge from the selected mission's route. Apply **Closed** (`CLOSURE`), refresh and inspect either a valid alternative or explicit unavailability. Review/approve a changed route before continuing; the confirmed hospital stays pinned. Choose **Reopened** (`REOPEN`) to remove the test closure. No alternative is guaranteed. Provider outage/future-clock options are test fixtures, not genuine HERE responses.

## Repeatable browser evidence

Run repository checkers through `/workspace/citybrain-cloud/browser_test.py` with a fresh `/tmp` output directory. `check_crew_browser.py` covers four roles/both legs/acceptance; `check_mission_browser.py` covers same-hospital diversion. Citizen, location, retained-data and keyboard checkers cover current recovery paths. Each owns and closes a disposable local service, blocks external browser requests and never retains credentials. These tests do not replace complete accessibility, physical-device, clinical or field validation. The full pytest suite still includes the disclosed historical-integrity failure.
