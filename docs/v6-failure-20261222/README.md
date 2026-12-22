# V6 Cloud TEST verification · 22 December

The tests below used real disposable SUMO and loopback Chromium sessions on Linux. The screenshots are synthetic and come from separate runs. No person tested a Mac or approved the product in this check.

## Simulator failure and earlier browser checks

Runtime 435a666 fixed terminal guidance. [Before and after](../V6_SIGNAL_REVIEW.md) shows the four workspaces. [Normal](normal.json) and [interrupted](interrupt.json) sessions compare a completed mission with a missing signal observation. The [first extracted package](package.json) used the [435a666 manifest](manifest.json). The [initial full run](pytest.txt) began before subsequent browser fixes and additional test collection. Its only failure was [historical integrity](integrity.json). [Legacy results](legacy.txt) and [focused tests](focused.txt) cover this run and subsequent simulator assertions.

The same runtime files passed the [original five workflows](original/results.json), [four-stream check](stream.json), [restart](restart.json), [M2 assessment](m2.json), [route exceptions](exception.txt) and [map alignment and rejection](ledger.json). The sample at 5 s had less than 0.5 CSS pixels between the indicated position and each rendered line on [Crew](crew-alignment.png), [Citizen](citizen-alignment.png) and [Monitor](control-alignment.png). The [rejection](lost-hospital-route.png) released the invalid hold. These checks do not measure map accuracy outside the fixture.

## M1-FOCUS-001 and M3-QA-001

[Initial browser failure excerpts](initial-browser-failures.txt) include a detached offer button, a transport wait for a state that could already have passed, an incident confirmation timeout with a disabled button during a concurrent run and a handover timeout. The cause of the disabled-button timeout was not isolated. No guard or timeout was relaxed.

At normal speed, focus on Accept moved to the document body as the offer countdown changed. Updating only the timer text in 1f3747d preserved [focus](focus.txt). The [eight damaged-response cases](response.json) passed on the corrected screen. Reproduce using `PYTHONPATH=. python tools/check_v6_response_browser.py --output NEW_DIRECTORY`.

A delayed response review showed acceptance at 203 s, measured hospital arrival at 246 s and preparation at 250.5 s. The old script first looked for motion after preparation. The corrected test samples motion immediately after acceptance, holds acknowledgment through arrival, then requires explicit preparation, crew confirmation and handover.

## M3-REV-001 · Coordination after arrival

After the ambulance reached the facility, both workspaces initially used transport revision 2. When either tab committed its action, the other tab received revision 3 but kept its old click handler because its labels were unchanged. [Both orders failed](order-before.json) with REQUEST_CHANGED. Rebinding on displayed ticket and revision changes fixed both orders. The server still rejects stale decisions. [Both completed](order-after.json), using revisions 2, 3 and 4. These two cases used manual stepping of owned SUMO through both legs, followed by two connected browser tabs. The second tab observed a later shared clock before acting.

The independent [four-role automatic-clock workflow](transport.json) recorded five hospital-leg positions and a measured arrival before acknowledgment, then explicit handover with one occupied bed and the ambulance released. [Incoming request](incoming-390.png) · [Hospital leg](hospital-leg.png) · [Handover](handover.png).

```bash
PYTHONPATH=. python tools/check_v6_arrival_browser.py --output NEW_ORDER_DIRECTORY
PYTHONPATH=. python tools/check_v6_transport_browser.py --output NEW_JOURNEY_DIRECTORY
```
