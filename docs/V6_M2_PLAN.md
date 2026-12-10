# M2 implementation plan — NOT AUTHORIZED YET

Prepared for the manual access/unblock request of 10 December 2026 IST. This is a plan only. First the user must personally open and test the V6 citizen→offer→actual navigation→confirmed incident-arrival journey and explicitly approve the next scope. Existing V5 automations do not authorize M2. No injury processing, hospital recommendation/reservation, second leg or new signal behavior is implemented by this document.

## Proposed bounded increment

After actual SUMO arrival **and crew confirmation**, show a compact assessment sheet. Keep the map and mission context; do not present an assessment before arrival or replace navigation with a dashboard. Support a patient count and anonymous TEST patient labels, injury-observation quick replies and a short optional description. No names, identifiers, diagnosis or treatment advice. All inputs remain disposable synthetic TEST observations.

Proposed flow: crew observations → deterministic local normalization/extraction → explicit per-patient observations with negation/uncertainty → explainable proposed capability requirements → editable crew confirmation → advisory fictional-facility matching. No unrestricted LLM, external/paid request, autonomous diagnosis or implicit ventilator requirement. Any real medical protocol remains outside authorization.

For a first approved version use a small documented English vocabulary and reviewed TEST rules. Preserve “no”, “not”, “possible”, “unknown” and patient association; unsupported or contradictory language requests qualified review instead of inventing certainty. Quick replies and text must use the same structured model. A generic injury cannot imply respiratory failure or equipment needs. Breathing/bleeding concerns are observations requiring qualified review, not automated treatment instructions. Crew confirmation is mandatory, visible and revisable.

## Fictional resource profiles and selection

Create at least three explicitly fictional TEST facilities at graph-validated reachable coordinates; do not attach invented capacity to real hospital identities. Distinguish reported available beds, ICU, **functional** ventilators, oxygen, trauma/orthopaedic/imaging/specialist/emergency-surgery capabilities and supplies. Show source, common-clock report time, freshness/expiry and unknown values. Labels such as TEST Trauma A are fictional services, not verified institutions or entrances.

Only confirmed human requirements become hard matching constraints. Handle combined resource demand across multiple patients without discarding per-patient uncertainty. Exclude stale/nonaccepting/insufficient/unknown-hard-requirement/unreachable candidates before estimated travel-time ranking. Explain suitability, exclusions, estimated route provenance and why a closer facility was unsuitable. Do not silently replace a chosen candidate after a draft changes. No field ETA claim.

**M2 will not reserve or decrement resources, obtain hospital acceptance, start a hospital route, release the ambulance, control signals or claim admission.** Resource reporting and recommendations alone cannot guarantee future capacity. Those actions remain M3/M4 and need subsequent authorization. First-slice AT_INCIDENT ownership remains held until a separately approved lifecycle extension exists.

## Engineering and acceptance after approval

- Add isolated V6 observation/requirement/facility adapters while preserving original Core, agents, experiments, V5 and pilot. Reuse actual legal graph/scorer/validator/cost contracts, not a new routing engine.
- Version-fence assessment submissions and candidate selection; preserve newer drafts; apply the existing uncertain-write and generation guards. No automatic replay on reconnect. Emit truthful durable TEST assessment/recommendation events; do not put free text or patient details into public tracking, URLs or browser storage.
- Regressions: no arrival bypass; negation, uncertainty, contradictory/unsupported terms; multiple patients/count mismatch; no inferred ventilator; explicit confirmation/edit invalidation; stale/insufficient/nonfunctional/unknown resources; unreachable closer facilities; deterministic ties; simultaneous edits/reconnect/stale events; no reservation/second-leg/signal/provider effects.
- Integrated actual UI acceptance: M1 arrival → assessment quick replies/text → reviewed per-patient proposal → crew confirmation → explainable fresh/reachable fictional facility candidates. Inspect meaningful mobile/desktop screens. Compare actual results with user feedback rather than equating backend tests with usability.

Exact next checkpoint: user runs the delivered first-slice package in current Chrome, confirms usable map/offer/navigation/arrival, reports concrete issues, then explicitly approves or revises this bounded M2 plan. Do not begin implementation automatically.
