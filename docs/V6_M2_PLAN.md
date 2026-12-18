**Standing authorization, 18 December 2026.** [Owner instruction](V6_USER_AUTHORIZATION_20261218.md) supersedes all earlier intermediate approval holds below, including the 9 and 15 December scopes. Continue M3, M4 and M5 in sequence with independent verification. Personal testing remains pending. Neither Mac execution nor production readiness is established.

# Bounded M2 implementation plan — AUTHORIZED BY EXCEPTION

Prepared10December2026 IST. On15December2026 IST the user explicitly authorized this bounded implementation after reproducing/resolving M1-RECOVERY-002 and M1-STATE-001, even while personal M1 testing remains pending. This is an authorization exception, not proof of personal acceptance; see V6_USER_HANDOFF_20261215.md. M3 reservations/acceptance/second leg and M4/M5 remain unauthorized. This document itself remains a plan, with actual implementation/evidence tracked in V6_PROGRESS.md.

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

Exact next checkpoint: resolve/verify the explicit M1 findings, implement and verify only this bounded M2, publish an updated TEST package and stop before M3. Keep M1 personal evaluation pending and solicit actual feedback through the delivered walkthrough.

Delivered bounded M2 runtime99adf232d530ea04caa3a4695e6563199f9a18a1 with actual integrated and exact clean archive Linux verification. See V6_M2_ACCEPTANCE_20261215.md/V6_PROGRESS.md. Personal M1 acceptance remains pending. The plan is no longer unimplemented; stop before M3 and obtain explicit next scope.
