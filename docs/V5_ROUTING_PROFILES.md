# Explicit offline TEST routing profiles

The **781-directed-edge pilot remains the default**, selectable without any bundle. An optional **4,672-directed-edge retained-expanded-test** profile now runs the actual four applications in a new disposable session. There is no in-place persistent-database/profile switch. Map display outside its boundary does not imply routing coverage.

Build a new bundle from retained licensed inputs (no download, experiment regeneration or original network overwrite):

```sh
python -m citybrain.live.network_import \
  --source simulation/chennai/network/chennai.osm.xml \
  --output /tmp/UNUSED-citybrain-expanded \
  --bounds 80.125 12.815 80.185 12.865 --license-confirmed
python -m citybrain.live.test_launcher --check \
  --routing-profile retained-expanded-test --routing-bundle /tmp/UNUSED-citybrain-expanded
python -m citybrain.live.test_launcher \
  --routing-profile retained-expanded-test --routing-bundle /tmp/UNUSED-citybrain-expanded
```

Use a genuinely unused output path. If the installed importer produces different semantics/geography/names, startup fails closed: investigate and review the difference rather than changing the validation report to enable it. Default startup remains `python -m citybrain.live.test_launcher`.

The loader checks bounded regular non-symlink files, license/review/source/bounds/count, actual network bytes, pinned routed topology, geographic alignment and road names. It independently rechecks available one-way/access/turn restrictions against the pinned retained OSM. XML external declarations are rejected before parsing the validated in-memory bytes. Merely setting an eligibility flag cannot activate another input. No provider calls, SUMO process, automatic input acquisition or spending occur.

Current retained audit: bounds80.125/12.815–80.185/12.865, 4,672 directed roads, 1,568 strongly connected components, largest3,082; disconnected fragments remain possible. Three separated legal sample routes took approximately4.78/3.21/1.25ms on this Cloud run; this is not a service latency guarantee. Source OSM SHA256 `3276d00790a4f4674ccc4b744da7260132be865a955a699106ce429ec3e36225`. Actual portable validation is linked in the sprint report.

**Facility limitation:** Tagore (`osm_7257289060`) has no match within the existing25m road rule in this profile and is labelled No road match/excluded. The threshold is not widened and no entrance is invented. The disposable expanded demonstration instead provisions Sri Meenachi Hospital, whose retained directed snap and demonstration route are actually reachable. Three retained facilities match/reach from that incident. This does not verify entrances, admission or clinical capabilities; capacity/capabilities are explicitly TEST reports.

Passenger-access proxy only. Wider Chennai service-boundary data, conditional/via-way/emergency access, entrances, field/institutional/fleet/provider validation and physical-signal authorization remain external gates. This is a bounded offline TEST expansion, not citywide emergency navigation.

Actual verification:17 profile contract tests (including tampering, alignment, names, separated paths, isolation and facility eligibility); full shared four-role lifecycle with both-leg closures/reopening/exact approval, explicit arrivals, individual acceptance and resource release on the expanded graph;80 sanitized meaningful screenshots at390/430/800/1440 in both themes. See [sprint evidence](V5_SPRINT_20261205.md).


Matching persisted TEST stores are now bound to actual graph identity; incompatible or nonempty unbound stores are preserved/refused. See [V5_ROUTING_PERSISTENCE.md](V5_ROUTING_PERSISTENCE.md); this does not implement an in-place network switch or legacy-data migration.


6 December acceptance adds actual in-bounds structurally unreachable destinations on both retained graphs: an independent directed-reachability oracle, routing failure, reachable comparison resource, ranking exclusion and rejected assignment with zero record changes. Coverage bounds do not imply connectivity. Both-profile restart/traffic/concurrency/context isolation and complete both-leg UI rehearsals remain separately verified; see V5_DAILY_20261206.md.
