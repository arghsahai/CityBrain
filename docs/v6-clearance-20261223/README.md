# M4-COVERAGE-003 · An occupied turn after the approach goes red

The ordinary program at 7732945699 showed red for slot 1 while a left-turning vehicle was still on its second internal lane. In the [TraCI observations](ordinary.json) the vehicle entered on permissive green at 38 s, yielded to slot 5, and reached the outgoing lane at 46.5 s. The first observed red at 45.5 s cannot serve as evidence of passage or a clear junction.

The cases repeat the [previous yield probes](../v6-movements-20261222/README.md) in separate owned SUMO 1.27.1 sessions with a 30 s warmup. All times below are absolute SUMO seconds at 0.5 s sampling. The slot 1 approach changed to yellow at the 40.5 s sample. Slot 4 stayed green throughout. Program 0 was read only. No pedestrians, collisions or teleports were observed.

| Left-turn case | First internal | Lane at first red, 45.5 s | First front on exit | Front ≥5 m into exit | Arrival |
|---|---:|---|---:|---:|---:|
| Alone | 38 | Outgoing | 41.5 | 43.5 | 46.5 |
| Opposing slot 4 | 38 | Outgoing | 45 | 46.5 | 50 |
| Opposing slot 5 | 38 | Second internal | 46.5 | 48.5 | 51.5 |
| Exit blocked | 90.5 | Incoming | 94.5 | 96 | 99.5 |

The blocked case waited outside. The blocker began moving again at 48.5 s. Entry was first observed with the next permissive green at 90.5 s. All moving probes entered on green. The 5 m distance comes from the reported vehicle length. It is a longitudinal proxy and does not verify rear geometry or that other movements are clear. These slow probes cannot set a safe clearance time or justify an intervention. No timing, priority or routing change.

Run in the restored environment using a new file. The tests independently repeat both sets of cases and compare the observations with their corresponding saved records.

```bash
PYTHONPATH=. python tools/check_v6_yield.py --clearance --output NEW_CLEARANCE.json
python -m pytest -q tests/v6/test_v6_yield.py tests/v6/test_v6_clearance.py
```
