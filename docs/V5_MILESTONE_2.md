# V5 milestone 2 — scoped TEST crew participation

Implemented on `feature/citybrain-v5-showcase`, from `9923ca5759af91770be6eb9208df2b2ee1f6d6b4`. This completes the next milestone identified in [milestone 1](V5_MILESTONE_1.md): scoped crew identities and authenticated fleet participation.

Operators register TEST ambulances, then enroll a `TEST-CREW-*` alias for one existing ambulance. Enrollment issues a random 256-bit bearer credential once. SQLite stores its SHA-256 digest, ambulance scope, expiry and revocation status, never the raw credential. Credentials expire after 12 hours, survive server restart with the same database and can be revoked immediately by the operator. Credential records have the existing 24-hour activity-based retention and a 100-record bound. Use new aliases after revocation; existing aliases cannot be rebound or overwritten while retained.

Crew authenticate through the existing sign-in form with their own credential. Their mission list contains only the current assignment of their scoped ambulance; other missions, fleet rows and assignment rankings are excluded. Crew can report availability and MANUAL_TEST position for their unassigned ambulance. During an assignment, position updates use the mission endpoint; fleet participation cannot release or overwrite an assignment. Crew can request a route, start an operator-approved leg, explicitly confirm arrival, enter the existing structured qualified TEST assessment and confirm a suitable hospital. Verification, assignment, route approval, cancellation, fleet ranking, enrollment, revocation, hospital-status writes and legacy operator/traffic APIs remain separately authorized. The operator retains its existing prototype controls.

Crew authorization is rechecked within the same `BEGIN IMMEDIATE` transaction as mission/position/fleet updates. It verifies current credential validity and both directions of the ambulance/mission association. Completion or cancellation removes mission access when the ambulance is released. Crew actions and route/position changes record the TEST alias in mission history. Client-supplied role/crew fields do not select authority. Public receipt output remains status-only.

The dashboard shows role-appropriate controls and uses the same records in operator and crew tabs. Enrollment displays a password field containing the newly issued token. Use **Show issued credential** to reveal it for private transfer through the local test workflow, then clear it. Clearing also masks the field again. It is never placed in URLs, localStorage, evidence or logs. Sign-out clears the issued token and mission view. An expired/revoked crew session clears private state on refresh (normally within five seconds). Server authorization takes effect immediately.

## Local walkthrough

Use the existing [local setup](V5_MILESTONE_1.md#run-locally) with a reusable disposable SQLite path. No new environment credentials or provider settings are required.

1. Sign in as operator. Enter a directed road position and register `TEST-1` in the mission panel.
2. In **Enroll TEST crew**, choose a test alias and `TEST-1`, then enroll. Transfer the issued credential privately and clear the field.
3. Sign in with the crew credential in a separate tab. Before assignment, report available/unavailable with an explicit manual road position.
4. The operator verifies a TEST report, ranks and assigns `TEST-1`. Refresh the crew view to see its assignment.
5. Crew recommends a route. The operator reviews and approves its exact ID; crew refreshes and starts the leg. Explicit manual positions/arrival/assessment and suitable hospital confirmation continue through both legs.
6. Completion releases the ambulance and removes the mission from the crew view. Operator revocation invalidates the credential, including on a separately opened connection.

Offline browser regression (installed Cloud Chromium adapter):

```sh
export PATH="/workspace/CityBrain/venv/bin:$PATH"
venv/bin/python /workspace/citybrain-cloud/browser_test.py tools/check_crew_browser.py --output /tmp/UNUSED-crew-browser
```

Outside Cloud, the repository script uses Playwright's Chrome channel, as do the existing browser checks. Screenshots and result.json go to a new output directory; no live process or token is retained.

## Validation and limits

See [Cloud restoration and historical audit](V5_CLOUD_VERIFICATION.md) for environment versions, actual test outcomes and the pre-existing historical-data failure. HTTP regressions cover cross-mission/cross-ambulance denial, prohibited role actions, spoofed authority, secret minimization, persistent recovery, expiry, revocation, assignment release, fleet availability and both mission legs with operator approval. The browser regression checks separate crew/operator views, both legs, enrollment/revocation and 800/390 px layouts without external requests.

These are locally enrolled TEST identities, not verified employees or institutional credentials. Position remains MANUAL_TEST; no GPS integration, dispatch, patient identifiers, diagnosis, genuine provider transaction or production Internet deployment is introduced. The next work includes richer driver guidance, concurrent-operator UX and institution-backed identity/facility integration. Scoped credentials remain valid for the ambulance's later assignments until expiry/revocation; they are not transferable to another ambulance.
