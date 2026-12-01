# Fresh CityBrain V5 Cloud verification — 1 December 2026

The selected task restored successfully: environment status reported running/connected, current observations, no failure and equal source/latest published configuration version `cecfgver_6b0e8b9d8d0c81928d47f74abe688040` (the provider-qualified ID has the same prefix on both). The saved environment listing reports **CityBrain-V5-Cloud**, ready/runnable, with `arghsahai/CityBrain` at `9923ca5759af91770be6eb9208df2b2ee1f6d6b4`. The restored workspace contains that clean feature-branch checkout, virtual environment, setup instructions and Chromium adapter. Processes are started afresh; a snapshot does not retain running services.

`git fetch origin` and `git ls-remote` independently confirmed the latest `feature/citybrain-v5-showcase` SHA equals that baseline. The current implementation includes persistent TEST mission/fleet state, explicit arrivals, route revalidation, two-leg routing, offline HERE ingestion and the unified dashboard. Its documented next milestone was scoped crew identity and authenticated fleet participation, now implemented in [milestone 2](V5_MILESTONE_2.md).

## Restored development tools

Run `export PATH="/workspace/CityBrain/venv/bin:$PATH"` first. The system Python alone does not contain the project packages, and SUMO is on the virtual environment's PATH.

| Check | Observed result |
| --- | --- |
| Python | 3.12.14 |
| SUMO and netconvert | 1.27.1 |
| TraCI | Imported from restored venv; launched SUMO against retained Chennai network, connected using API 22, advanced to 1.0 seconds and closed successfully |
| pyproj | 3.8.0 |
| Dependencies | `python -m pip check`: no broken requirements |
| Chromium | 156.0.8078.79, `/usr/bin/chromium`; actual headless browser checks passed |
| Git | 2.56.1; fetch and remote ref reads succeeded; feature-branch commit/push verified separately in the task result |

The TraCI probe loaded the retained network without experiment routes or an output directory. No historical experiment was generated. Pytest's existing isolated simulation tests use temporary output paths.

## Why historical validation fails

The historical validator loads `verification/historical-hashes.json` from `docs/final-integration-evidence.tar.gz` and compares individual files under `experiments/results`. The frozen manifest expects **2,172 files**; this fresh checkout contains **24**. All retained files have matching SHA-256 hashes and sizes. There are **2,148 missing**, zero extras and zero changed files.

- Every missing path matches `.gitignore:22`, `experiments/results/*/`. None is tracked in HEAD or present in the reachable history after fetching all configured remote branches. The repository is not shallow and sparse checkout is not enabled. No existing ignored/untracked files were found under the results directory. These are absent ignored working-tree artifacts, rather than tracked files dropped from checkout.
- The original final-integration verification explicitly counted ignored results when it recorded 2,172 matches. That statement describes the original workstation's filesystem; committing a hash manifest did not commit the corresponding ignored files. The restored Cloud setup notes already recorded the same 24/2,148 split before this task.
- The two tracked compact S08 archives each contain **302** files whose full logical paths and hashes match missing entries. Thus **604** missing paths are preserved inside these archives, but remain unextracted and cannot satisfy the individual-file validator. The other **1,544** missing paths are not in those compact archives. They include full matrix runs, trial outputs omitted from the compact S08 packages and smoke directories.
- No LFS, submodule, DVC or configured external evidence store was found. The other inspected documentation archives contain separate integration/replay evidence, not the missing historical tree. No additional evidence was found in the workspace delivery folders. Whether the original ignored files survive on the original workstation or external backups cannot be established from this checkout.

The root cause is unavailable historical working-tree data in the published/restored environment, not a manifest/hash regression. A complete repair requires authentic original files and verification against the unchanged manifest; compact archives alone are insufficient. Nothing was extracted, regenerated, removed or modified under `experiments/results`. The historical validator and its test remain unchanged and failing.

The [machine-readable audit](v5-cloud-historical-audit.json) records counts by missing directory, archive coverage and SHA-256 fingerprints. The frozen manifest payload hash remains `1bf2510c2b84d2f0373f2add1745d606905daa97239f990fbd87dba6ebe8459e`; its containing archive remains `1651c211117c5fc3a4c2cfa3ad7df47affe43dc9922ab7ccd9b604181d85d96e`.

## Validation results

- Baseline full pytest: **505 passed, 1 failed** in 51.03 s. Sole failure: `tests/test_chennai.py::test_historical_integrity`.
- Milestone 2 full pytest: **510 passed, 1 failed** in 68.09 s. Same historical failure; no skips or suppressed assertions.
- Targeted crew/mission/HTTP tests: **17 passed** in 7.74 s. Five new crew regressions verify authorization, credential recovery/revocation/expiry, fleet participation and both journey legs.
- All ten legacy compatibility scripts passed. Python compilation, JavaScript syntax and diff checks passed.
- Existing mission browser walkthrough passed, including same-hospital diversion and explicit completion. Existing live browser passed Cesium/SVG alignment, hospital scope, logout, freshness/closure handling and 800/390 px layouts. Existing HERE browser passed offline REPLAY flow/incident/closure checks with zero genuine requests.
- New crew browser passed enrollment, one-time credential clearing, separate operator/crew views, authenticated availability, both legs with operator approval, completion and clearing revoked session state. Zero external requests/page errors; 800/390 px screenshots checked for overflow, 390 px screenshot visually inspected.

Sanitized outcomes are retained in [milestone 2 evidence](v5-milestone2-evidence.json). Browser artifacts and routine command logs are in `/tmp/citybrain-v5-verification` on this task's computer; they contain no role credentials. The original mission and new crew browser checks use disposable in-memory state; persistence is checked via separate SQLite connections in regression tests.

No main change, merge or paid/provider request was performed. Restoring the saved environment worked; making the full historical dataset available remains a separate data-restoration need.
