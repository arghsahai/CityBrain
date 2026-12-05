# Separate retained/wider OSM import pipeline

`python -m citybrain.live.network_import` imports an explicitly supplied licensed local OSM XML extract into a **new directory outside the repository**. It never downloads input, replaces the pilot, regenerates experiments, starts SUMO or activates a new application graph. The retained pilot remains the 781-edge regression reference and actual app routing coverage.

Reproduce the executed retained-input audit with a fresh output directory:

```sh
export PATH="/workspace/CityBrain/venv/bin:$PATH"
python -m citybrain.live.network_import \
  --source simulation/chennai/network/chennai.osm.xml \
  --output /tmp/UNUSED-citybrain-expanded \
  --bounds 80.125 12.815 80.185 12.865 \
  --license-confirmed
```

Dependencies: existing SUMO/netconvert 1.27.1, sumolib and pyproj. `--license-confirmed` attests an authorized ODbL-compatible OSM input; do not pass it for data whose acquisition/use is not authorized. No provider or paid endpoint exists in this pipeline. XML input is bounded to 512 MiB; saved version/source/network/topology fingerprints, commands and importer warnings support review. Raw XML output includes process metadata/path comments, so stable **topology_sha256** is the repeatability comparison, not a claim of byte-identical XML across paths/times.

The importer preserves legal SUMO connections and passenger-class permissions as a **prototype proxy**, conservatively removes explicitly private/prohibited/destination/other restricted or unreviewed conditional-access roads, and removes complete edge shapes outside the requested bounds. A second import can rebuild junction endpoints, so bounded repeated boundary checks prune any newly extended out-of-bound geometry or fail explicitly. No boundary-clipped invented road or inferred legal turn is created. Empty/non-finite/inverted geography, existing/repository outputs, failed imports and unbounded index segments fail explicitly; diagnostic files remain in the new output directory.

Audits cover source one-way direction, retained node-based no/only turn restrictions, unresolved conditional/except/via-way or unsupported relations, actual WGS84 shape bounds, coordinate roundtrip, complete-segment uniform spatial index, midpoint matching, strongly connected components, directed legal route pairs and measured search time. Spatial matching tests geometric distance only; it does not infer heading or silently select between ambiguous directed roads. Current road matching/authorization UI is unchanged. Unresolved restriction/access findings prevent the artifact becoming eligible even for separate review; eligibility is never application activation or field certification.

Actual retained-input result: **4,672 directed passenger-proxy edges**, **1,568 strongly connected components**, largest **3,082 edges**. Removed **785** restricted/conditional-access edges, **140** initially out-of-bound complete shapes and **2** junction-rebuilt boundary extensions. Actual bounds `[80.1250009969, 12.8150091505, 80.1849604803, 12.8649976359]` lie inside the requested selection. Audited **136** imported one-way edges and **one** available node-turn restriction, with zero resulting direction/access/turn findings and no unresolved retained restriction relations. This is the supplied extract’s evidence, not verification of missing citywide restrictions.

Three legal route pairs were sampled within the largest component, separated by approximately **5.46 km, 4.25 km and 2.47 km**, with measured Dijkstra searches approximately **4.45, 3.05 and 1.30 ms** on this Cloud run. Coordinate roundtrip max **2.03e-9 m**, indexed midpoint match max **1.06e-12 m**. These synthetic query timings are not mobile/server concurrency benchmarks or field ETA validation. Disconnected components remain visible; no claim that all imported places are mutually reachable is made. See [actual portable audit](v5-retained-expanded-import-audit.json).

Eight regressions passed: finite/ordered bounds, directed component separation, full-long-segment spatial matching, output/license preservation, actual SUMO OSM import with one-way/private-access/no-left-turn checks, stable topology across separate imports and unchanged source/pilot bytes. The generated network/index are in the new temporary output; only sanitized audit/code/tests/docs are committed.

Remaining gates: larger authorized ODbL-compatible extract covering the intended Chennai service boundary and all referenced restriction members; conditional/via-way/emergency-access review; entrances and facility access; geographically distributed independent routes and performance/concurrency budgets; parameterized PilotGraph integration and regression against the frozen 781-edge application graph; role UI coverage/ambiguity acceptance. This pipeline uses more retained geography but **does not expand the live application's routing coverage**, establish citywide service or authorize acquiring paid data.


## 5 December integration follow-up

The preceding importer-only limitation describes that original increment. [Explicit routing profiles](V5_ROUTING_PROFILES.md) now integrate the audited4,672-edge retained graph into a fresh disposable four-role TEST session with pinned semantics/geography/names and restriction/facility gates. The781-edge pilot remains default/selectable. Other inputs remain unreviewed; no citywide/field coverage claim.
