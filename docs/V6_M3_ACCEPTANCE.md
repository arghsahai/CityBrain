# M3 · Fictional hospital coordination

Run `python -m pytest -q tests/v6` and `PYTHONPATH=. python tools/check_v6_transport_browser.py --output /tmp/new-m3` from the Cloud venv. Use a fresh output directory. See [walkthrough](V6_LOCAL_TEST.md) and [accounting](V6_ARCHITECTURE.md).

The [real browser journey](v6-m3-20261218/result.json) exercised four workspaces, a staff report, crew confirmation, actual incident arrival, a provisional reservation, disconnected and damaged acceptance, preparation, five measured hospital-leg positions, a second SUMO arrival, crew confirmation and handover. One bed remained occupied. No external requests or browser errors. A first screenshot exposed a false stale-report warning after the staff member's own update and missing mobile navigation links. Corrected and reran the journey. The backend competition test uses two simultaneous actual SUMO incidents and one free bed.

[390 px request](v6-m3-20261218/incoming-390.png) · [430 px request](v6-m3-20261218/incoming-430.png) · [800 px dark](v6-m3-20261218/incoming-800.png) · [1440 px](v6-m3-20261218/incoming-1440.png) · [Crew second leg](v6-m3-20261218/hospital-leg.png) · [Handover](v6-m3-20261218/handover.png)

This evidence covers the bounded example on Linux. It does not establish universal reachability, personal acceptance, clinical capacity, field navigation, Mac execution or a hosted preview. No automatic discharge of occupied units. The prototype supports cancellation of provisional requests only. Accepted journeys require handover or a fresh disposable session on terminal failure.
