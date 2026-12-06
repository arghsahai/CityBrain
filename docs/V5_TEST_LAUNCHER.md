# Disposable CityBrain V5 TEST launcher

From the repository, with its Python environment activated:

```sh
python -m citybrain.live.test_launcher --check
python -m citybrain.live.test_launcher
```

The second command starts only on **127.0.0.1:8784**, creates a fresh temporary 0700 directory/0600 SQLite database, two available MANUAL_TEST ambulances, a reported accepting facility with four beds, ICU/trauma/oxygen/isolation capabilities and scoped TEST crew. Genuine HERE/provider requests are disabled even if provider keys exist in the environment. SUMO and Chromium are not needed to serve the application; they are required for separate simulation/browser verification. Use `--port 0` to choose a free loopback port, or `--port N` for an explicitly selected port.

The launcher prints all four URLs, with **/control first**, the public `/start` first-use guide, and the path to `PRIVATE-TEST-access.json`. Open that file in a private editor on the machine running the server. It contains temporary operator, ambulance-scoped crew and facility-scoped hospital tokens, the corresponding URLs and suggested TEST incident coordinates/directed edge. Copy only the matching token into the workspace's **Access token → Sign in** field. Citizen reporting needs no login. Credentials remain in tab memory, never browser storage; do not paste them into chat, screenshots, terminals, logs or Git. Crew enrollment expires after 12 hours; all access ends when this disposable server stops. Facility reports expire after 15 minutes and must be refreshed by facility staff during longer rehearsals.

Press **Ctrl-C** for clean shutdown; SIGTERM also removes the session directory/database/access file. Unrelated files and original research data are untouched. Abrupt SIGKILL/machine termination cannot run cleanup: remove only the exact private temporary session directory after confirming the server stopped. Restart creates new data and new credentials, never restores an old TEST assignment automatically.

## Manual four-role rehearsal

Use separate tabs for the four workspaces and keep the private access file outside screenshots.

1. Open `/control` and sign in with the operator token. Open `/crew` and `/hospital` with their respective scoped tokens. The hospital has an initial fresh TEST capacity report.
2. In `/citizen`, select a retained pilot road on the map or open **Advanced coordinate recovery** to enter the suggested incident coordinates from the private file. Optional one-shot location requires explicit consent and must lie inside the pilot. Confirm location/TEST attestation, enter minimal incident type/details without personal information, and submit. Keep the receipt privately; the receipt field/timeline clear on leaving the page and require explicit re-entry for recovery.
3. In control **Missions**, refresh/select the report, enter the suggested incident directed edge if ambiguous, **Verify mission**, then **Rank available ambulances**. Select a resource card, inspect its source/estimated travel time/distance, and explicitly **Assign selected ambulance**. Assignment rechecks availability; selecting is not assigning.
4. In crew, refresh the assignment and **Recommend mission route**. In control, refresh and **Approve exact mission route**. Refresh crew, then **Start approved TEST leg**. Navigation guidance is approximate road geometry, not field-validated instructions. ETA never proves arrival.
5. For controlled disruption, control **Current TEST journey** → **Controlled offline disruption**: choose an actual directed road on the route, select **Close road · synthetic TEST**, then **Apply TEST condition & reassess**. This condition affects all TEST missions using that shared road. The older Traffic offline panel remains available as an advanced alternative. This may yield an alternative or UNAVAILABLE if no legal alternative exists. Review changed geometry and explicitly approve the exact new recommendation before continuing. Use **Reopen a closed road · synthetic TEST** to remove the synthetic closure and reassess/review again. Active closed roads remain selectable after reloading and signing in again. No genuine HERE request occurs.
6. While parked, stop TEST device sharing if active, then crew **Manual TEST position** → enter a point on the active route, the corresponding directed edge, then **Update MANUAL_TEST position** in Mission actions. Repeat with the recommendation's actual destination geometry (available in route evidence). Do not invent GPS motion. Optionally use explicitly consented TEST device sharing, with accuracy/freshness displayed, and stop sharing when done.
7. At the incident destination, check explicit TEST arrival and **Confirm arrival**. Complete the contextual accident-site assessment: patient count, crew-reported urgency, required services/capabilities, transport requirement and qualified TEST attestation. **Save crew assessment**.
8. **Find suitable TEST hospitals**, select an actual candidate, and **Send TEST transport request**. In hospital, inspect incoming request, reported capacity/capabilities and estimated arrival provenance; check qualified TEST attestation and **Accept TEST transport** (or test decline). This reserves TEST capacity; it is not clinical admission.
9. Refresh crew, confirm suitability of the accepted destination, recommend the hospital route, obtain separate exact operator approval, and start the hospital leg. Repeat manual progression from the current actual TEST position; do not reset to the initial ambulance location.
10. At the hospital destination, explicitly attest and confirm arrival. Verify COMPLETED in mission history, ambulance release and closed transport reservation. Private citizen lookup shows only recorded state/time. Repeat only with new disposable TEST reports.

The separate isolated SUMO demo is opt-in, owned simulation only. See V5_SIGNAL_PRIORITY_CONTRACT.md; do not confuse synthetic junctions or saved recording playback with Chennai signals/live telemetry.

## Private Cloud access and Apple Silicon fallback

Verified in this session: the managed Cloud instance advertises **SSH port 22 only**, no HTTP preview entry. No `open_cloud_preview` tool is offered here. Cloud loopback URLs above are **not links reachable from your Mac**. The public `codex` CLI/tcp-tunnel capability has not been verified; do not install a guessed CLI or repeat an unsupported tunnel command.

For native authenticated Cloud preview, the environment owner can add **HTTP Previews → app port** in **Edit Environment**, apply to this chat and recheck the supplied private URL. The current server deliberately accepts loopback only with strict Host/Origin guards; a hosted preview needs a separately reviewed trusted-proxy/host integration, not weakening guards or public binding. On a supported Codex desktop client with the native forwarding tool, forward the running loopback app port and use the exact returned local URL. This tool is absent in this chat, so no forwarding success is claimed. The Cloud desktop is another supported private viewer when available; it does not create a transferable app URL. An actual shared-Chrome attempt in this session failed before loading the app with “the gaas-browser node_repl sandbox cannot be disabled”; no interactive browser success is claimed.

## Apple Silicon MacBook Air M4 setup

Verified: a clean Cloud/Linux Python 3.12 environment installed from `requirements-live.txt` starts all four roles and saved-recording playback **without TraCI, SUMO binaries, pytest or Playwright**. macOS package installation, Safari/Chrome behavior and actual device installation have **not** been executed here. These are instructions for the user; development continues exclusively in Cloud.

### New checkout (simplest)

Use an unused directory; Git refuses to clone into an existing nonempty directory. Do not overwrite your current CityBrain checkout. Install a native Apple Silicon Python 3.12 with your trusted installer. If Homebrew is already installed, `brew install python@3.12` is an option; no Homebrew installation or paid service is required by the application.

```sh
cd ~
git clone --single-branch --branch feature/citybrain-v5-showcase https://github.com/arghsahai/CityBrain.git CityBrain-V5-TEST
cd CityBrain-V5-TEST
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-live.txt
python -m citybrain.live.test_launcher --check
python -m citybrain.live.test_launcher
```

Use an existing authorized GitHub sign-in if Git requests it. Never put access tokens in clone URLs or shell arguments. Python 3.10+ is supported by the launcher;3.12 is the verified/recommended version. `uname -m` and `python3.12 -c "import platform; print(platform.machine())"` should show `arm64` for a native M4 setup; Rosetta/x86 package behavior is not verified.

### Existing checkout (only when clean)

First inspect `git status --short --branch`. If it lists edits, an unfamiliar branch or work you need to keep, leave it alone and use the separate clone above. For a clean checkout intended for this TEST branch:

```sh
git fetch origin
git switch feature/citybrain-v5-showcase
git pull --ff-only origin feature/citybrain-v5-showcase
source .venv/bin/activate
python -m pip install -r requirements-live.txt
python -m citybrain.live.test_launcher --check
python -m citybrain.live.test_launcher
```

Stop on branch-switch/fast-forward conflicts; do not reset, force-push or automatically stash someone else's work. If `.venv` does not exist, create it with the Python 3.12 command above.

### Open and stop

Open `http://127.0.0.1:8784/control` first, then `/citizen`, `/crew`, `/hospital`; `/start` is the first-use guide. These URLs work on the **Mac running the launcher**. The identical address on Cloud is not remotely reachable from your Mac. In Finder, Go → Go to Folder can open the exact printed private access-file directory; open PRIVATE-TEST-access.json in a private editor. Copy only the matching operator/crew/hospital token into that workspace; Citizen needs none. Do not print the file or paste it in chat, screenshots, logs or URLs. Ctrl-C cleanly stops the process and deletes only its disposable session. Each restart needs the new tokens.

The pilot781 profile and its retained data are already in the checkout; do not build/regenerate research or prepare a wider graph to open the app. The optional expanded profile has separate instructions in V5_ROUTING_PROFILES.md and needs SUMO's netconvert only to build a new bundle, not to open the default application.

### Dependency boundaries

| Purpose | Needed | Not needed |
| --- | --- | --- |
| Four-role TEST app and existing saved SUMO JSON playback | Python 3.10+ (3.12 recommended), `requirements-live.txt`: sumolib 1.27.1 and pyproj 3.6–<4; retained repository assets | TraCI, SUMO executable/netconvert, pytest, Playwright, HERE keys |
| Generate a new owned synthetic SUMO recording / expanded import | Applicable `requirements-chennai.txt`, SUMO 1.27.1 executable + netconvert on PATH, TraCI 1.27.1 for simulation; paired explicit simulation flags | Paid APIs, physical signals, original research regeneration |
| Python regression suite | `requirements-chennai.txt` adds pytest and TraCI; SUMO/netconvert for owned integration tests | Genuine providers |
| Automated browser checks | Developer Python environment plus Playwright and compatible Chromium/Chrome; Cloud uses its restored offline adapter | Browser automation packages for ordinary app users |

### Troubleshooting

- `python3.12: command not found`: install a trusted Python 3.12 and open a new terminal. Do not install an unverified Codex CLI/tunnel to run the app.
- Missing module: activate this checkout's `.venv`, check `python -m pip --version`, then install `requirements-live.txt`. A pyproj build/architecture error requires compatible native Python/wheel; macOS package behavior is untested. Do not disable TLS verification.
- Port8784 busy: keep the other service intact; use `python -m citybrain.live.test_launcher --port 0` and use its exact printed URLs.
- Cannot reach page: keep the launch terminal running and use the printed loopback URL on the same computer. Phone/Mac access to Cloud needs a separately supported private connection; localhost is not remote access.
- Invalid role credential after restart/reload: open the current private file and use the matching token. A workspace link never grants authority. Facility reports expire after 15 minutes; update them before a long rehearsal.
- Device location outside Chennai coverage: use the supplied manual TEST incident location and map, not physical driving. A Mac/iPhone location outside the routing area is correctly rejected.
- Ambiguous road: use actual highlighted directed-road candidates, select one and explicitly retry. An unavailable route may have no legal alternative; never invent a road or force an approval.
- Unknown action outcome: reconnect, refresh authoritative state and explicitly acknowledge it; no automatic resubmission. Restart a disposable session only when deliberately abandoning that scenario.



## PWA/offline behavior

The application now supplies original 192/512 icons, a standalone manifest and a public-only offline shell. Browser installation depends on the platform; native macOS/iOS/Android installation has not been exercised here. Only offline.html, public CSS, manifest and icons enter the service-worker cache. Application HTML, API responses, credentials, private receipt keys and GPS coordinates never enter that cache. Offline navigation shows a dedicated disconnected screen with no report form, no submission success, no queue/retry and a requirement to reconnect/re-authenticate. The Linux Chromium regression actually disconnected the browser, verified the exact cache inventory, rejected a private API read and confirmed zero POST/replay requests and no browser local/session storage.


## Optional actual SUMO saved-motion panel

The launcher can load a pre-generated, bounded, read-only isolated recording without starting a simulator:

```sh
python -m citybrain.live.test_launcher --signal-demo-recording /path/to/comparison.json
```

To create a new authorized disposable synthetic recording separately, use the reviewed command (choose a new output outside the repository):

```sh
python -m citybrain.signal_priority --matched-demo --enable-simulated-priority --output /tmp/UNUSED-priority-demo
python -m citybrain.live.test_launcher --signal-demo-recording /tmp/UNUSED-priority-demo/comparison.json
```

Only the explicit paired simulation flags authorize this owned synthetic SUMO fixture. Existing historical experiments are never regenerated. In control → SUMO replay, select normal/priority, scrub saved time and play/pause; the schematic uses actual recorded simulation-metres positions and signal states, never authenticated live traffic. The matched 70→51 second ambulance travel example has increased background mean time loss (~10.01→19.38 seconds). Source/metrics/restoration limitations remain visible. Missing or invalid recordings prevent this optional launcher configuration from starting; legacy valid recordings without frames show metrics only.


Hospital defaults now separate incoming requests, accepted transports and request history. Use **Update reported availability and capabilities** to edit the facility report; **Facility source and access limitations** contains retained source metadata. Estimates distinguish request-time from remaining reviewed-route values; ETA never proves arrival. Acceptance still requires explicit qualified TEST attestation and is never clinical admission.


## Optional expanded retained TEST area

The pilot remains default. Follow [V5_ROUTING_PROFILES.md](V5_ROUTING_PROFILES.md) to build/review a new retained bundle and explicitly select the4,672-road disposable profile. `--check` also validates that selection. The expanded demonstration uses reachable Sri Meenachi Hospital; unmatched Tagore is excluded without widening road matching. Private credential/shutdown/provider rules above remain unchanged.

## Ambiguous directed-road recovery

If ranking, assignment, route recommendation or manual TEST position rejects an ambiguous direction, use **Choose the intended TEST road**. Inspect an actual candidate and its highlighted directed geometry (geometry arrow is not device heading). **Use this road for explicit retry** only fills the recovery field; explicitly retry the action named in the panel. Dismiss returns focus to that action. Changing mission, manual coordinates, resource or session invalidates pending recovery; no automatic replay or guessed direction occurs. GPS updates still reject ambiguous fixes and require explicit manual recovery where needed.


If the TEST server is replaced with another routing area while a tab remains open, the current app clears its old map/private session and offers **Reload matching TEST map**. Reload and explicitly sign in again; no report/action is resubmitted. Never reuse an old database under a different profile or edit its identity metadata to bypass validation.


Citizen submission now shows a pending state and blocks a second send until the first outcome. Editing a newer draft does not change the already-submitted payload; newer edits remain unsent. Known duplicate rejection keeps the existing receipt. If a committed response is lost, the outcome stays unknown and no report is replayed: reconnect/review/acknowledge before any explicit next submission. A response discarded after leaving/switching sessions does not restore its private receipt. Always keep received receipts privately.


The optional `http://127.0.0.1:8784/start` guide shows the actual server’s routing area/count, four role-entry cards, private-access instructions and an expandable complete demonstration. Links grant no role; staff sign in separately. The guide itself sends no POST and stores no credentials. Its routing/recording labels are server rendered and not cached. This loopback URL is not a private Cloud preview reachable from another device.


Facility availability saving shows pending confirmation and blocks a duplicate save. Editing capacity/capabilities/notes while it is pending keeps a newer unsaved draft; the reported summary still reflects the actual server report. An earlier acknowledgment does not submit those newer edits. Save again explicitly when ready. Session/connection loss still clears private drafts, and uncertain outcomes require refresh/acknowledgment without replay.


Leaving/reloading a crew page starts a best-effort scoped GPS stop early in navigation, with pagehide fallback; the browser watch stops and sharing never resumes automatically. Offline delivery or a killed browser cannot guarantee immediate server confirmation. Last fixes still expire under the existing freshness/session limits; explicitly start again with consent when appropriate. This is browser-tested TEST behavior, not verified background/mobile fleet tracking.


## Ready-to-run faculty recording and device sign-off

After the minimal install, the same launcher can include the packaged actual synthetic recording without SUMO/TraCI:

```sh
python -m citybrain.live.test_launcher --signal-demo-recording docs/v5-release-qa-20261206/sumo-matched-recording.json
```

It is a validated declared **saved** matched record, not live/physical telemetry. [Faculty expected-results script and offline backup](V5_FACULTY_DEMO.md), [physical-device checklist](V5_DEVICE_ACCEPTANCE.md), [current independent QA](V5_RELEASE_QA_20261206.md). Normal Cloud Chromium reports no installability prerequisites missing and decodes both 192/512 icons; this is not actual macOS/iPhone/Android installation. Private/incognito installability denial is expected. A Mac running this launcher needs no Cloud tunnel; a phone cannot use the Mac's localhost without separately supported secure private access and guard review.
