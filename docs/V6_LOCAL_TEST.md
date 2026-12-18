**Standing authorization, 18 December 2026.** [Owner instruction](V6_USER_AUTHORIZATION_20261218.md) supersedes all earlier intermediate approval holds below, including the 9 and 15 December scopes. Continue M3, M4 and M5 in sequence with independent verification. Personal testing remains pending. Neither Mac execution nor production readiness is established.

# Run CityBrain V6 through hospital handover

This is a new V6 citizen/crew experience, separate from V5. It includes confirmed incident arrival, anonymous TEST observation processing, crew-confirmed requirements and fictional facility matching. M2 was authorized by an explicit exception15December2026 while personal M1 acceptance remains pending. M3 adds fictional resource holds, hospital acceptance, actual second-leg movement and handover. No login or credentials are needed **only in this explicit, disposable loopback TEST mode**. Do not expose this server publicly or change its Host/Origin guards.

## Fastest personal test: extracted ZIP + double-click

Download **CityBrain-V6-TEST.zip** from this session, extract it completely into a new folder, then double-click **Start-CityBrain-V6.command**. No Git, Codex CLI, access token, map key or Cloud tunnel is required to run the extracted folder. Do not run the script from inside the ZIP viewer.

Prerequisite: **native Python3.12**, Apple Silicon and macOS14+. If Python3.12 is absent, install it once; with an existing Homebrew installation: `brew install python@3.12`. Verify native architecture with `python3.12 -c "import platform; print(platform.machine())"` (Apple Silicon should print `arm64`, not a Rosetta `x86_64` interpreter). The declared SUMO1.27.1 ARM64 wheel targets macOS14+.

The script creates only the dedicated `.venv-v6`, installs `requirements-v6.txt` from public PyPI on first setup, starts the **existing** `python -m citybrain.v6 --local-test` command, waits for actual running SUMO/server state, then opens Citizen and Crew in the default browser. Use current Chrome for supported testing. Keep Terminal open; Ctrl-C shuts down the owned child and its disposable state. Later launches reuse matching dependencies. There is no automatic Git update and no credentials are printed or stored.

If Finder blocks a downloaded script, inspect it and use the normal Finder Open control, or run `bash Start-CityBrain-V6.command` from the extracted folder. Do not disable macOS security globally. A non-venv `.venv-v6`, symlink or incompatible Python environment is preserved/refused rather than overwritten. Use a new extracted folder if necessary.

**Verification limit:** this extracted package, first setup, paths containing spaces, actual SUMO citizen/crew journey and shutdown are tested on Linux. Native macOS/automatic browser opening have not been executed here. This Cloud session never controls or modifies your Mac.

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

## Safely update an existing V6 clone

Check `git status --short` first. If there are local changes, preserve them before updating; these instructions do not reset or stash your work. In a clean V6 clone:

```bash
git fetch origin feature/citybrain-v6-intelligent-emergency-navigation
git switch feature/citybrain-v6-intelligent-emergency-navigation
git merge --ff-only origin/feature/citybrain-v6-intelligent-emergency-navigation
bash Start-CityBrain-V6.command
```

## One-command startup, after manual setup

```bash
python -m citybrain.v6 --local-test
```

Use current Chrome/Chromium for the documented browser workflow. Chromium was tested here; native Safari/Firefox and macOS execution remain untested. Default port 8786, real-time simulator speed ×1. Two fictional ambulances and a fresh SQLite TEST database are created automatically in a private temporary directory. SUMO starts automatically; no separate GUI, coordinate entry, credentials or route approval is needed. Keep this terminal open. Initialization can take a few seconds. If the port is occupied, use `--port 8787` and change the URLs accordingly. For an accelerated parked demonstration, `--speed 5` advances five simulation seconds per wall second; ETA and offer expiry are labelled in simulation time.

| Workspace | URL | First-slice status |
| --- | --- | --- |
| Citizen | http://127.0.0.1:8786/citizen | Map pin, confirmation, actual report, response tracking |
| Crew | http://127.0.0.1:8786/crew | Offer, actual SUMO navigation, arrival confirmation, anonymous TEST assessment and fictional facility advisory choice |
| Monitor | http://127.0.0.1:8786/control | Read-only synthetic fleet/event monitor, not the future full control centre |
| Hospital | http://127.0.0.1:8786/hospital | Fictional inventory, requests, preparation and handover |

These URLs refer to the machine running the command. They are **not Cloud preview links**. This Cloud instance currently advertises SSH22 only, with no supported private HTTP portal verified. In the access session, shared Cloud browser startup failed twice with “the gaas-browser node_repl sandbox cannot be disabled”; no forwarding tool was offered. No working tunnel/private preview is claimed and no unsupported CLI tunnel instruction is provided. The Cloud service is left running on loopback for this testing session, but that does not make its Cloud-local URL reachable from your Mac. If your Codex right panel offers New tab (+) → Desktop and the viewer opens, you can try those URLs **inside that Cloud desktop’s Chrome**, not your Mac browser; viewer/user access is not yet verified. For an owner-only hosted preview, an owner would need to add the exact HTTP preview port8786 under Edit Environment → HTTP Previews → Apply to this chat; a supported connection and safe Host/Origin integration would still need verification. Neither public binding nor a guessed URL is a remedy. The server is not publicly exposed. Your Mac must remain running for a demonstration you launch on it; no work has been executed on your Mac by this session.

## Manual demonstration

1. Open Crew in one tab and Citizen in another. Crew starts as **Ambulance 1 · Available**. No login screen.
2. In Citizen, tap a supported road or **Try the suggested TEST location**. You can move the pin by tapping the map. **Use my location** asks explicit consent and browser permission; a Mac outside the retained Chennai area will correctly fail coverage validation.
3. Suggested supported incident: longitude **80.16719160399133**, latitude **12.831481101577763**. The button places this point; do not type coordinates into the application. Coverage is the retained 781-directed-edge pilot, not citywide routing.
4. **Confirm this location → Send TEST report**. This creates an actual backend incident. Duplicate commands/near-identical recent pins reuse a report; no disconnected automatic resubmission.
5. CityBrain chooses a free ambulance by estimated legal road travel time. Citizen identifies the resource awaiting a response. Crew receives its offer automatically, with no refresh. If another resource was chosen, select that fictional ambulance in Crew while idle.
6. **Accept & navigate**. The server reserves the ambulance transactionally. The route appears; the owned SUMO process inserts a vehicle and verifies its actual route by read-back. The marker starts moving only from TraCI measurements. ETA is an estimate, including free-flow assumptions where offline traffic observations are absent; signal delays are not predicted. No background traffic or green-priority intervention is introduced in M1.
7. Switch between Citizen and Crew. Both show the same mission and simulator clock. Crew shows approximate geometry-derived next maneuver, remaining distance, destination and estimate. Recenter resumes follow after dragging the map. Zoom controls, cursor-anchored wheel/trackpad scrolling and two-finger pinch are available; map arrow keys pan and +/− zoom. Gestures change the camera, never simulator positions. This is road-level, passenger-access-proxy TEST navigation, not lane guidance or a real driving aid.
8. Wait for **SUMO arrival detected**, then press **Confirm incident arrival** in Crew. ETA reaching zero alone cannot authorize arrival. Citizen then shows crew-confirmed arrival. The resource stays reserved until handover.
8a. In Crew, choose1–4anonymous TEST patients. Enter observations or use the quick selections. Try **No bleeding; possible fracture**: bleeding is absent and fracture uncertain, so neither becomes an automatic hard capability. Unknown/contradictory wording asks for qualified review. Supported English terms are bleeding, breathing difficulty/shortness of breath, reported fracture/broken arm/leg/bone, head injury, burns and unresponsive/unconscious. This is a limited deterministic TEST vocabulary, not diagnosis or treatment. Generic injuries never infer a ventilator.
8b. **Review proposed requirements**. Review every patient and warning, explicitly edit resource needs and check the crew-review acknowledgment. One bed per patient is mandatory in this fictional model. The secondary **Confirm requirements & match only** option filters three fictional facilities by fresh reported functional resources, patient counts and legal reachability, then orders eligible options by estimated offline traffic-aware travel time. Expand exclusions/resources for explanations. At normal launch without observations, ETAs are labelled free-flow estimates.
8c. For an advisory preview only, make an **advisory choice** and focus its H marker. This reserves no capacity, sends no hospital notification and starts no transport. The ambulance remains at the incident. Editing invalidates confirmation/recommendations/choice; refreshing options clears the advisory choice explicitly. Reports expire at1800simulation seconds from launch; renew a report in Hospital or start fresh. No real institution/capacity is claimed.
8d. If another crew tab updates the same assessment, unsent observations are retained with an explicit reconciliation choice. No automatic merge/replay occurs. The default Citizen/Monitor feeds and duplicate report responses omit observations/requirements; crew access is only a trusted loopback TEST workspace selector, not production authentication. No observations are written to browser storage or URLs.
8e. For the full journey, use **bleeding** on one anonymous card, review the proposal, tick the review acknowledgment and choose **Confirm & request hospital** directly. If you explored the advisory path, use Edit observations and repeat review first. The nearest eligible offer normally goes to TEST Trauma B for this example. Check the actual destination on Crew.
8f. In **Hospital**, choose the matching fictional facility. Accept the incoming request, then confirm preparation. Declining or allowing the hold to expire tries the next eligible facility. Crew can cancel an unanswered hold. If no option remains, renew fresh free units under **Update resources & intake** and choose **Check again** on Crew. The optional simulated acceptance setting acts after ten simulation seconds. It does not prepare or complete a handover.
8g. Watch the automatic second journey. Confirm hospital arrival in Crew only after the simulator detects arrival. Choose **Confirm TEST handover** in Hospital. Check that Crew is ready again and the bed is occupied. Staff reports change free units only. Restart for clean synthetic inventory.
9. Try fallback in a **fresh** run: decline the first offer, select the other ambulance and observe the next offer. Alternatively let the default 120 **simulation** seconds expire; at ×1 this is about two wall minutes. After both decline/time out, the report explicitly shows no available supported route.
10. Test disconnect using browser offline tools, then reconnect. Updates resume from authoritative state; writes pause offline. If a write response was lost, review and acknowledge the refreshed mission before another mutation. Nothing automatically replays a report/acceptance. No receipt, credential, GPS or mission data is stored in browser storage. Navigating away clears the citizen's page-local report selection; this first slice has no persistent receipt-recovery system.

**Clean shutdown:** Ctrl-C in the launcher terminal stops its owned SUMO process and removes its disposable database and demand files. It never touches historical research. Start the command again for clean resources. Simulator failure is terminal and clearly labelled; automatic reconnection must not pretend the old mission was restored. Restarting a fresh TEST session and reopening both workspace URLs is the supported recovery; the old mission is not restored. An already-open updated tab detects the replacement server, clears its previous report/route and shows **TEST session restarted → Open fresh TEST session**. Press that button to reload explicitly; no old report or acceptance is replayed.

## Repeatable engineering checks

```bash
python -m pytest -q tests/v6
PYTHONPATH=. python tools/check_v6_browser.py --output /tmp/NEW-v6-browser
```

The browser check additionally needs Playwright/Chromium (the Cloud has both). Choose a new output directory. It launches its own disposable SUMO and local service, inspects actual motion/arrival and tests reconnect/lost responses/timeout/decline. It never regenerates historical experiments. The known historical integrity failure remains visible in a full `python -m pytest -q` run; the full suite is not green.

## Troubleshooting access and startup

- **“480” in a Cloud preview:** no application480response was reproduced. Initial internal checks found no listener/server/SUMO and connection refusal (HTTP000). After starting, all four routes return200; invalid Host/Origin still returns403. Without the user's preview UI/network trace and a functioning private connection, the specific meaning of480is unestablished. Do not confuse a Cloud proxy/UI output with an app HTTP status.
- **Connection refused on your Mac:** the command must be running **on that Mac**; Cloud localhost is another machine. Keep the terminal open and wait for READY. This session's Cloud server is not a hosted link.
- **Port already in use:** stop your previous TEST terminal or use `bash Start-CityBrain-V6.command --port 8787`; use8787in all URLs. The helper never kills another listener.
- **SUMO cannot start / no matching distribution:** check native ARM64 Python3.12 and macOS14+; read the printed installation/runtime error. Do not regenerate the retained network/research. Retry from a complete new extracted folder.
- **HTTP403:** use the exact printed `http://127.0.0.1:PORT` URL, no reverse proxy/custom hostname. Guards are intentional; do not disable them.
- **TEST session restarted:** the server/database was replaced. Press **Open fresh TEST session** in each tab, then begin a new report/crew session. Previous missions are not restored or resubmitted.
- **Simulation failed:** stop and restart a fresh TEST session, then reopen both URLs. No restoration of the old mission is claimed.
- **App stops after closing Terminal:** expected for a local disposable demo. The double-click helper owns the app and shuts it down; it is not a background production service. Cloud lifetime/suspension after task idle remains platform-controlled, not guaranteed by a detached process.

## Four-workspace corridor demonstration

For the retained signal demonstration run `bash Start-CityBrain-V6.command --traffic normal --priority` in a fresh terminal from the extracted folder. The launcher prints all four URLs. Open Hospital and Monitor alongside Citizen and Crew. This opt-in scenario stages the fictional fleet, suggested incident and facilities farther along the same pilot to cross the reviewed junction. The standard launch keeps the earlier locations and ordinary signals. Choose normal, moderate, heavy or queue as the traffic argument. Generated demand lasts 1,800 simulation seconds.

Follow the report and handover instructions above with one bleeding observation and the primary request action. Watch the blue ambulance, H destination and S junction. The Monitor timeline shows actual simulator decisions. A green outline means permissive yield, solid green means protected, amber means clearance and red means stop. Passage is recorded only on the expected exit lane. Depending on queue, timing and the normal signal phase, no grant may be necessary or feasible. No operator switches a signal. For exact timing use the automated journey in V6_SIGNAL_REVIEW.md.
