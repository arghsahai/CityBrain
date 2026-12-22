# M4-COVERAGE-002 · Permissive turn under ordinary traffic

The [four single probes](ordinary.json) established lane paths. The [contention check](yield.json) tests where the left turn waits. Each case starts a fresh owned SUMO 1.27.1 session on the same pinned network. All probes use the same passenger-class TEST type capped at 3 m/s. The left turn starts 20 m from the end of the incoming lane, its opponent 22 m. The blocked case instead places a vehicle on the receiving lane with a 16 s stop at 8 m. The program remains 0 and the signal remains `GgrrGG` at every sample. No light writes, other demand or pedestrian movements.

| Opponent or obstacle | Stopped on approach (s) | First internal lane (s) | Stopped inside (s) | Second internal lane (s) | First observed outgoing (s) | SUMO arrival (s) |
|---|---:|---:|---:|---:|---:|---:|
| None | 0 | 8 | 0 | 8.5 | 11.5 | 16.5 |
| Slot 4 | 0 | 8 | 2.5 | 11.5 | 15 | 20 |
| Slot 5 | 0 | 8 | 4.5 | 13.5 | 16.5 | 21.5 |
| Stopped vehicle | 10.5 | 19 | 0 | 20 | 23 | 28 |

The two stopped columns count 0.5 s samples below 0.1 m/s after insertion. Other columns give elapsed simulation time. In both cases with opposing traffic the left turn stopped on the first internal lane at 9 s. The opposing vehicles reached their respective outgoing lanes at 11.5 and 12 s. Events sampled together cannot be ordered more precisely. With the exit obstructed, the blocker resumed motion at 18.5 s before the turn entered. No collision was reported. An internal observation alone would have overstated passage.

Run from the repository root with the restored virtual environment and a new output filename.

```bash
PYTHONPATH=. python tools/check_v6_yield.py --output NEW_YIELD.json
python -m pytest -q tests/v6/test_v6_yield.py
```

The regression runs all four cases again and checks both the event order and the saved measurements. These low-speed probes measure ordinary yield behavior within a single phase. They cannot establish a safe clearance interval or a benefit from intervention. Keep 7732945699 under ordinary control. The [signal review](../V6_SIGNAL_REVIEW.md) describes the distinct downstream priority contract.
