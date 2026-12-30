# Offline evidence and replay guide

[Audit](REPORT.md) · [Detailed register](issue-register.md) · [CSV](issue-register.csv)

All paths below are relative to the repository root. This evidence is tied to revision `fb56c7f056162c877e3155e325a1149a343a9985` and the original local files listed in [inventory.csv](inventory.csv). The ignored documentation and 14 historical reports may be absent from a fresh checkout. Private environment files are intentionally excluded. The scripts write their own summaries inside `audit/`. Preserve a copy of the delivered audit if rerunning because timings, month labels and runtime metadata may change.

## Local execution

The recorded environment was Windows, Python 3.11.9 from the local Python311 installation, Node 24.11.0 and existing Python and Node packages. [environment.json](environment.json) contains versions, direct dependency comparisons and Python import references. The default shell's Python was a different interpreter. In addition to the project packages, the analysis uses SciPy for component labeling and packaging for requirement parsing. No packages were installed.

Use a disconnected workspace with this exact reviewed revision. The Django and integration scripts use [offline.py](offline.py) to disable dotenv ingestion, clear relevant service settings in the process, set a temporary random Django key, and block Python socket connections and address resolution. This is a guard for these known code paths, not a general sandbox. Database settings are switched to SQLite in memory before Django setup. Report writes, provider calls and SMS are intercepted. No server, browser, deployment endpoint, physical device or provider is required. Do not run the live pipeline or collect the root smoke test directly for this replay.

```powershell
$python = Join-Path $HOME 'AppData\Local\Programs\Python\Python311\python.exe'
& $python -B -X utf8 audit/inventory.py
& $python -B -X utf8 audit/observations.py
& $python -B -X utf8 audit/replay.py
& $python -B -X utf8 audit/worker.py
& $python -B -X utf8 audit/physics.py
& $python -B -X utf8 audit/replicates.py
& $python -B -X utf8 audit/checks.py
& $python -B -X utf8 -m pip --disable-pip-version-check check
```

The production build was invoked programmatically with the checked-in Vite configuration, the runner loader and writes disabled. The following PowerShell command uses the existing installation and keeps the build in memory.

```powershell
Push-Location frontend
try {
  node --input-type=module -e "import {build} from 'vite'; let b=await build({configLoader:'runner',build:{write:false}}); console.log(b.output.map(f=>[f.fileName,Buffer.byteLength(f.code || f.source)]))" 2>&1 | Tee-Object -FilePath ../audit/frontend-build.txt
} finally {
  Pop-Location
}
```

The fixture scripts reproduce discrepancies at the audited revision. A corrected version should change their outputs. The assertion checks in `checks.py` and `verify.py` attest to this snapshot, including known failures, and are not proposed as green acceptance tests for a repaired system.

## Evidence index

| Producer | Output | Interpretation |
|---|---|---|
| [inventory.py](inventory.py) | [inventory.csv](inventory.csv), [environment.json](environment.json) | Byte counts, text lines, hashes, symbols, Python compile checks and package versions. Generated caches, dependencies and private configuration contents excluded. |
| [observations.py](observations.py) | [observations.json](observations.json), [thresholds.csv](thresholds.csv) | Real local files plus manufactured parser and GEE-response cases. 9 sigmas × 3 inventories × 5 radii. Empty join summaries have only a zero count, so distance fields are blank. |
| [replay.py](replay.py) | [replay.json](replay.json) | Direct CLI orchestrator at 0.1σ and 2σ in demo mode. DB loader simulates empty results. Writes and model initialization intercepted. Executes notebook code cells in order with display suppressed, demo generator in offline mode and uncredentialed smoke script. Cell numbering includes Markdown. |
| [worker.py](worker.py) | [worker.json](worker.json) | Django deployment checks, dry-run migration plan, Django test command, migrations, real seed_data, one mocked live branch and two demo runs. CLI negative control for disabled LLM. |
| [physics.py](physics.py) | [fits.csv](fits.csv) | Ten rates and eight designs. Uses unmodified synthetic observation and inversion implementations. The least-squares baseline knows the origin. Seconds include baseline calculation and runtime overhead. |
| [replicates.py](replicates.py) | [replicates.csv](replicates.csv) | Thirty layouts with seeds 1100–1129, each paired across C/D, C/C and D/D. Independent random layouts replace the target-derived seed. Original forward model and solver used. |
| [checks.py](checks.py) | [checks.json](checks.json) | Mask and grid checks, analytic invariants, signed and absolute errors, interval coverage, paired bootstrap, consistency checks. |
| Vite production transformation | [frontend-build.txt](frontend-build.txt) | Captured warning and uncompressed asset byte lengths. No writes to frontend/dist. |
| [verify.py](verify.py) | Console assertions | Checks internal links, IDs, classifications, evidence shapes, source references and file digests without modifying the audited code. |

### Data and worker design

- Rasterio initially located an incompatible PROJ database in the installed environment. The raster scripts select the installed Rasterio package's own proj_data in the audit process before import. They check EPSG 4326 and use the supplied affine grid. No external maps, lookup or raster resampling were used.
- The GEE fixture bypasses provider construction and returns a chosen count, regional mean and SD, and seven features. It tests transformation after acquisition. It cannot measure real sampling variation, retrieval accuracy, availability or response format.
- The threshold table's `default_no_db` inventory is the library fallback. `explicit_demo_csv` deliberately supplies the file path that the standard orchestrator omits. `anchored` calls the placement helper with 55 dummy facilities around up to 15 highest ranked points, three placeholder operator choices and seed 42. The full generator is separately tested in replay.py with its normal operator list, with output intercepted in memory.
- Worker tests run the background function synchronously in one process with no HTTP exposure. The fake GEE call returns the actual CSV frame. STAC returns an empty list. Five plumes are generated by the project. Three dummy facilities are created at the first three generated coordinates to ensure that all downstream paths are exercised. The same deterministic wind fixture is passed for all five. Diagram and report counts should not be interpreted as field performance.
- The SMS sink returns success without transmission. Search and language model calls are intercepted. No template reports are exported. The isolated CLI test at the end of worker.py uses the same fictitious DB inventory, unlike the empty-DB tests in replay.py.
- In worker.json, `counts` means candidates, plumes, attributions and reports as recorded by the run. `linked` means actual associated scored rows, plumes, attributions, reports, inversions and tasks at completion. `actual` lists target, estimate, absolute percentage error and solver convergence. `displayed` is extracted from the worker's console after stripping ANSI controls. The driver seeds Python random with 870 for reproducibility. The application itself does not guarantee these display draws.
- The simple least-squares baseline fits a single nonnegative amplitude with known origin. Fits use supplied solver settings except the explicitly described short-budget and invalid-input checks. Median, mean and sample SD use the solver's rounded absolute percentage errors. The paired 95% interval resamples seed-level differences with replacement, not individual receptors. APE means absolute percentage error in percent. Coverage counts reported intervals containing known synthetic truth.

## Limits

The project test suite discovered zero Django tests. The live smoke module exited with status 1 under the missing-credential guard, as expected. The scientific and persistence evidence comes from independent audit scripts. The environment-wide pip check reported conflicts involving arcosparse, copernicusmarine, datasets, gtts, moviepy, optimum-onnx, python-doctr, tensorflow and unstructured-client. These packages are outside the 23 declared direct dependencies. This is evidence of a shared runtime, not a clean-environment resolution test.

No live retrievals, real credentials, outbound messages, actual model invocations, dynamic security attack testing, external research or advisory queries were performed. No known-vulnerability clearance is implied. MySQL-specific locks, transaction isolation, production gateway enforcement, provider semantics and service-level capacity were not verified. Audit scripts use the checkout as reviewed and should themselves be reviewed before execution on changed code.
