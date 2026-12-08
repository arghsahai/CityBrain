# Run the first CityBrain V6 TEST journey

This is a new V6 citizen/crew experience, separate from V5. It ends at confirmed incident arrival. Hospital/assessment/priority phases require your approval. No login or credentials are needed **only in this explicit, disposable loopback TEST mode**. Do not expose this server publicly or change its Host/Origin guards.

## Apple Silicon MacBook setup

macOS execution has **not** been tested here. The following dependency/launch procedure was verified in a fresh Linux virtual environment in the published Cloud. PyPI was checked: Eclipse SUMO 1.27.1 publishes a `macosx_14_0_arm64` wheel; this recipe targets Apple Silicon with macOS 14 or newer and Python 3.12. Older macOS needs a separately verified compatible SUMO installation; do not assume the wheel works there.

Use your authorized GitHub access. Clone a new folder so active work is not overwritten:

```bash
git clone --branch feature/citybrain-v6-intelligent-emergency-navigation --single-branch https://github.com/arghsahai/CityBrain.git CityBrain-V6
cd CityBrain-V6
python3.12 -m venv .venv-v6
source .venv-v6/bin/activate
python -m pip install -r requirements-v6.txt
sumo --version
python -c "import traci, sumolib, pyproj; print('V6 dependencies imported')"
```

Install Python 3.12 first if it is absent (for an existing Homebrew installation: `brew install python@3.12`). Do not place GitHub tokens in commands, repository files or logs. Network access is needed for authorized clone/dependency installation; application operation uses locally retained geography and owned SUMO, without HERE or map tile requests.

## One-command startup, after setup

```bash
python -m citybrain.v6 --local-test
```

Use current Chrome/Chromium for the documented browser workflow. Chromium was tested here; native Safari/Firefox and macOS execution remain untested. Default port 8786, real-time simulator speed ×1. Two fictional ambulances and a fresh SQLite TEST database are created automatically in a private temporary directory. SUMO starts automatically; no separate GUI, coordinate entry, credentials or route approval is needed. Keep this terminal open. Initialization can take a few seconds. If the port is occupied, use `--port 8787` and change the URLs accordingly. For an accelerated parked demonstration, `--speed 5` advances five simulation seconds per wall second; ETA and offer expiry are labelled in simulation time.

| Workspace | URL | First-slice status |
| --- | --- | --- |
| Citizen | http://127.0.0.1:8786/citizen | Map pin, confirmation, actual report, response tracking |
| Crew | http://127.0.0.1:8786/crew | Offer, accept/decline, actual SUMO navigation, arrival confirmation |
| Monitor | http://127.0.0.1:8786/control | Read-only synthetic fleet/event monitor, not the future full control centre |
| Hospital | http://127.0.0.1:8786/hospital | Explicit future-phase gate, no hospital workflow in M1 |

These URLs refer to the machine running the command. They are **not Cloud preview links**. This Cloud instance currently advertises SSH22 only, with no supported private HTTP portal verified. No working tunnel or native preview is claimed and no unsupported `codex tcp-tunnel` instruction is provided. The server is not publicly exposed. Your Mac must remain running for a demonstration you launch on it; no work has been executed on your Mac by this session.

## Manual demonstration

1. Open Crew in one tab and Citizen in another. Crew starts as **Ambulance 1 · Available**. No login screen.
2. In Citizen, tap a supported road or **Try the suggested TEST location**. You can move the pin by tapping the map. **Use my location** asks explicit consent and browser permission; a Mac outside the retained Chennai area will correctly fail coverage validation.
3. Suggested supported incident: longitude **80.16719160399133**, latitude **12.831481101577763**. The button places this point; do not type coordinates into the application. Coverage is the retained 781-directed-edge pilot, not citywide routing.
4. **Confirm this location → Send TEST report**. This creates an actual backend incident. Duplicate commands/near-identical recent pins reuse a report; no disconnected automatic resubmission.
5. CityBrain chooses a free ambulance by estimated legal road travel time. Citizen identifies the resource awaiting a response. Crew receives its offer automatically, with no refresh. If another resource was chosen, select that fictional ambulance in Crew while idle.
6. **Accept & navigate**. The server reserves the ambulance transactionally. The route appears; the owned SUMO process inserts a vehicle and verifies its actual route by read-back. The marker starts moving only from TraCI measurements. ETA is an estimate, including free-flow assumptions where offline traffic observations are absent; signal delays are not predicted. No background traffic or green-priority intervention is introduced in M1.
7. Switch between Citizen and Crew. Both show the same mission and simulator clock. Crew shows approximate geometry-derived next maneuver, remaining distance, destination and estimate. Recenter resumes follow after dragging the map. Zoom controls remain available. This is road-level, passenger-access-proxy TEST navigation, not lane guidance or a real driving aid.
8. Wait for **SUMO arrival detected**, then press **Confirm incident arrival** in Crew. ETA reaching zero alone cannot authorize arrival. Citizen then shows crew-confirmed arrival. The resource stays reserved at the site; there is no unimplemented hospital completion claim.
9. Try fallback in a **fresh** run: decline the first offer, select the other ambulance and observe the next offer. Alternatively let the default 120 **simulation** seconds expire; at ×1 this is about two wall minutes. After both decline/time out, the report explicitly shows no available supported route.
10. Test disconnect using browser offline tools, then reconnect. Updates resume from authoritative state; writes pause offline. If a write response was lost, review and acknowledge the refreshed mission before another mutation. Nothing automatically replays a report/acceptance. No receipt, credential, GPS or mission data is stored in browser storage. Navigating away clears the citizen's page-local report selection; this first slice has no persistent receipt-recovery system.

**Clean shutdown:** Ctrl-C in the launcher terminal stops its owned SUMO process and removes its disposable database and demand files. It never touches historical research. Start the command again for clean resources. Simulator failure is terminal and clearly labelled; automatic reconnection must not pretend the old mission was restored. Restarting a fresh TEST session and reopening both workspace URLs is the supported recovery; the old mission is not restored.

## Repeatable engineering checks

```bash
python -m pytest -q tests/v6
PYTHONPATH=. python tools/check_v6_browser.py --output /tmp/NEW-v6-browser
```

The browser check additionally needs Playwright/Chromium (the Cloud has both). Choose a new output directory. It launches its own disposable SUMO and local service, inspects actual motion/arrival and tests reconnect/lost responses/timeout/decline. It never regenerates historical experiments. The known historical integrity failure remains visible in a full `python -m pytest -q` run; the full suite is not green.
