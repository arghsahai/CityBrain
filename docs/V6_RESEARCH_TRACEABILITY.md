# V6 literature and implementation traceability

Availability checked 9 December 2026 IST from Cloud. Availability is not a scientific review. No novelty, clinical benefit, lives saved, or field-readiness claim is established. First-slice dispatch is deterministic legal travel-time selection, not a trained multi-agent model. Historical studies and frozen evidence remain unchanged.

## Reviewed material and decisions

| Source / access level | Actual finding reviewed | V6 decision / limit |
| --- | --- | --- |
| [Google navigation help](https://support.google.com/maps/answer/3273406), navigation instructions reviewed | Select destination, start navigation, show alternative routes only if available; contextual bottom information card; location acquisition can fail | Original map-first offer→navigation interface, minimal contextual actions, explicit position provenance. No copied assets, Maps scraping or commercial API |
| [Google directions help](https://support.google.com/maps/answer/144339), directions instructions reviewed | Blue recommended route, gray alternatives; map point selection; ETA is an estimate and road rules/signage prevail | Clear blue actual route, pin confirmation, approximate guidance label. No fabricated alternatives or validated turn instructions |
| [MapLibre documentation](https://maplibre.org/maplibre-gl-js/docs/), introduction/ESM integration reviewed | WebGL style-controlled map, markers and camera APIs; v6 ESM worker deployment | Evaluated local 6.21.0 ESM and 5.7.1 browser builds; road/DOM-marker alignment did not meet Cloud visual acceptance. Neither is shipped; dedicated SVG Mercator renderer uses the same retained roads/poses with one projection. No library-bug attribution, external tiles, glyphs or API keys |
| [SUMO TraCI Python](https://sumo.dlr.de/docs/TraCI/Interfacing_TraCI_from_Python.html), connection/step/read-back sections reviewed | Commands advance owned simulation; last-step values, explicit close; subscriptions are per-step | One owned worker, simulator clock, route read-back and actual TraCI poses; arrival event then crew confirmation; terminal failure stops stepping. No signal writes |
| [District trauma resources](https://pmc.ncbi.nlm.nih.gov/articles/PMC4897990/), abstract reviewed; full article accessible but not comprehensively appraised | A 2013 cross-sectional district referral-hospital assessment reported gaps in specialist staffing, continuous radiography and trauma resources despite physical infrastructure | Future approved model must distinguish functional resources, trained staff, availability and freshness from a hospital label. This single-site study does not validate CityBrain facility choices |
| [Direct versus referred trauma](https://pmc.ncbi.nlm.nih.gov/articles/PMC4613414/), abstract reviewed; full article accessible but not comprehensively appraised | 572-patient observational sample: referred group more severely injured; reported mortality difference was not statistically significant (P=.20) | Future evaluation must account for severity/selection and transfer burden; do not claim reduced mortality from simulation travel times |
| [OSM copyright](https://www.openstreetmap.org/copyright) and [tile policy](https://operations.osmfoundation.org/policies/tiles/), availability verified | ODbL attribution applies; tile service is separate from licensed geographical data | Preserve attribution; no runtime OSM tile requests or bulk tile acquisition. Retained geographic roads are not live traffic |

## User-provided research requiring deeper review

| Reference / proposed topic supplied by user | Access result | Decision / pending evidence |
| --- | --- | --- |
| [Integrated two-phase dispatch/routing](https://www.nature.com/articles/s41598-026-56495-5) | Request unavailable | Motivation supplied by user only; no paper findings asserted. First slice separates report/offer/accept/actual execution. Read full text before claiming contribution against this work |
| [Queue spillback and background impacts](https://doi.org/10.1049/itr2.12518) | Request unavailable | Future approved priority design must include downstream capacity/background delay; no priority implemented now |
| [Queue-discharge preemption](https://www.sciencedirect.com/science/article/pii/S240589632032629X) | Request unavailable | Later compare clearance policy with queue discharge; no findings or benefit claimed |
| [Multi-agent traffic management](https://doi.org/10.1186/s12544-018-0317-5) | Request unavailable | Coordinator/advisory agent boundaries are an engineering design; novelty comparison pending |
| [Trauma transfer PMID23960371](https://pubmed.ncbi.nlm.nih.gov/23960371/) | HTTP203 generic PubMed page; abstract not verified | No study conclusions used |
| [Trauma transfer PMID26313071](https://pubmed.ncbi.nlm.nih.gov/26313071/) | HTTP203 generic PubMed page; abstract not verified | No study conclusions used |
| [Injury destination requirements](https://doi.org/10.1097/TA.0000000000003627) | Request unavailable | Later crew-confirmed deterministic requirements need qualified review; no autonomous diagnosis |
| [PIB framework](https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2279073&lang=2&reg=48) | HTTP200/title verified; policy text not appraised | Context only; not institutional endorsement |
| [CAG audit](https://www.cag.gov.in/en/audit-report/details/121067) | HTTP200/title verified; report not appraised | Future audit review, no derived clinical assumptions |
| [Tamil Nadu TAEI](https://nhm.tn.gov.in/about-taei/) | HTTP200/title verified; programme details not appraised | Future institutional integration gate; fictional resources only |
| [112](https://112.gov.in/) | Request unavailable | Real-emergency guidance retained; no integration, dispatch or affiliation claimed |

Later approved evaluation: matched seeds/demand/resources/scenarios for A shortest-distance+normal signals, B traffic-aware, C traffic+priority, D traffic+hospital selection, and integrated V6. Measure dispatch/response/appropriate-care time, travel/stops/distance, unsuitable selections/reservation conflicts, background delay, signal conflicts/restoration, decision latency and recovery. Do not run new research experiments or infer lives saved now. Full-text access, quality appraisal and prior-art comparison remain research gaps, not blockers to this bounded engineering TEST slice.
