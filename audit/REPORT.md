# Methane Shadow Hunter | Independent audit

**Decision — withhold operational and regulatory acceptance.** Restrict use to isolated teaching and research demonstrations with fictitious facilities and external delivery disabled. No fixes were applied.

Reviewed 30 December 2026 on Windows at Git revision `fb56c7f056162c877e3155e325a1149a343a9985`. This assessment covers the supplied workspace, including local documentation and previously generated reports. It makes no determination that any real facility emitted methane or violated a rule.

[Detailed issue register](issue-register.md) · [Filterable CSV](issue-register.csv) · [Reproduction guide](REPRODUCE.md) · [File inventory](inventory.csv) · [Dependencies and imports](environment.json)

## 1. Executive summary

The decisive problem is the **chain of evidence**. A candidate can be selected from a regional statistic, assigned a simulated plume when the catalog is empty, attached to a nearby organization, then described as a satellite-confirmed leak. The software can finish every stage without establishing a source, an independent rate or even a measured plume. Three independent failures compound this problem.

1. **The displayed API benchmark is manufactured.** The worker draws individual errors and the summary independently, derives estimates and intervals for display and always says converged. For a returned estimate of 228.0794 kg/h with 0.90% error, one log displayed 196.39 kg/h and 14.67%. This is a direct code and runtime finding, with no inference about intent. The standalone CLI prints the actual solver output. See [worker evidence](worker.json) and R01.
2. **The physical calculation is circular.** The pipeline takes an existing rate, creates synthetic observations from it and tries to recover it. The report uses the original rate. The displayed error cannot establish accuracy on satellite measurements. Neither an individual release nor its responsible operator is independently verified. See R02–R05.
3. **Successful status fails to guarantee a valid record.** With controlled inputs all three worker runs completed with zero inversion rows. The first stored all five synthetic plumes as non-synthetic. The next two referenced those first-run plumes. The chart accumulated three copies of the same event rates. The intended access policy is also overridden at the application layer. See R06–R09 and R21.

There are **46 register entries** covering 7 critical, 27 high, 10 medium, 1 low and 1 informational observation. Severity reflects the consequence under the intended deployment. It does not estimate exploitability or incident frequency.

### What can be defended today

| Claim | Independent assessment |
|---|---|
| The system can read a supplied dataset, rank rows and simulate an attribution workflow | Reproduced, including a template-only CLI path with external integrations stubbed. |
| It can display real product data when configured | Integration code exists. No provider operation or current API compatibility verified. |
| 94% detection accuracy, 312+ active leaks, 4.2M tons equivalent, continuous monitoring | Static landing-page values, with no corresponding evaluation or operating history in the workspace. |
| It distinguishes industrial emitters from natural variability | No such classification or independent evaluation was found. |
| It estimates a leak from measured satellite concentrations with calibrated 95% bounds | Contradicted by the operational input path and simulation controls. |
| It identifies operators precisely and can drive compliance actions | Unsupported. A closest-site association and a text template cannot establish causation, jurisdiction or an exceedance. |

### Audit boundary

I inspected the 87 tracked files as an inventory, traced the implementation paths and included 29 local documentation, output and editor files in the [manifest](inventory.csv). I examined the four supplied datasets, one notebook, both seed commands, existing reports, Python and JavaScript manifests, deployment settings and local runtime behavior. Three ignored environment files were excluded from the manifest content. I checked only non-sensitive mode, page size, threshold and radius settings from those files. No secret values are included. Dependencies, caches, Git internals and compiled bundles were treated as generated or third-party material, not subjected to line-by-line source review.

Testing used local fixtures, a disposable SQLite database, a CPU solver, and an in-memory frontend build. No real database, remote service, live advisory source, model provider or messaging system was contacted. Security work was a defensive control review. It excluded offensive vulnerability discovery, exploitation and attack simulation. The [guide](REPRODUCE.md) differentiates executed tests, isolated simulations and static conclusions.

## 2. Project architecture reconstruction

The intended users appear to be environmental analysts and response or compliance staff. The repository combines a command-line research prototype, a Django service and a React application. Each surface defines part of what a detection means.

```mermaid
flowchart TD
  CSV[Bundled hotspot CSV] --> D[Count z score]
  G[Earth Engine 30-day mean] --> P[Masked sample and pseudo-count]
  G -. failure .-> CSV
  P --> D
  D --> T[Simulated tasks marked acquired]
  D --> S[Synthetic plume generator]
  D --> A[Worker SMS path before attribution]
  CM[Separate annual AOI catalog query] --> J[Nearest facility]
  CM -. empty or failed .-> S
  S --> J
  F[Facility DB or synthetic inventory] --> J
  J --> I[Top five rates generate synthetic receptors]
  I --> Q[PyTorch fit and diagnostics]
  J --> R[Top three original rates to report generator]
  R --> MD[CLI Markdown or worker database]
  Q --> L[Separate CLI and worker logs]
  DB[(Django run and domain tables)] --> U[Dashboard and alerts]
  MD --> U
  G2[Separate map and company GEE queries] --> MAP[Leaflet and charts]
  DB -. mixed-unit fallback .-> MAP
  M[Embedded demo points] -. last fallback .-> MAP
```

The missing connections matter. Simulated task IDs never constrain the live catalog query. The fitted rate does not feed report generation. The GEE map analysis is an independent pathway. The diagram shows data dependency, not proof of external availability.

| Area | Actual responsibilities and boundaries |
|---|---|
| Entrypoints | `src/pipeline.py:96-526` runs synchronously and writes Markdown. `server/api/views.py:375-877` duplicates the sequence in a daemon thread and incrementally persists results. `demo_pipeline.ipynb` uses a five-candidate variant. |
| Observations | `src/data/sentinel5p.py` loads CSV or constructs a GEE query. The GeoTIFF loader has no production caller. `src/data/carbonmapper.py` parses feature metadata and generates synthetic plumes. There is no high-resolution raster retrieval and processing step in the orchestrators. |
| Inventory and fusion | `src/data/infrastructure.py` tries the Django database first, then an explicitly supplied file or generated sites. `src/fusion/` scores every row, simulates tasks and selects the nearest facility within a radius. `generate_demo_industries.py` and the server OSM seeder create fundamentally different inventories. |
| Physics and text | `src/plume/` supplies toy dispersion, optimization and wind. `src/agent/` combines fixed rules, prompts, tool outputs, optional Ollama or Gemini and web enrichment. |
| Persistence | `server/api/models.py` defines nine domain models. PipelineRun links to detections, tasks, plumes, attributions, inversions and reports. MethaneHotspot and Facility are global. Relationships are nullable or unresolved in several writer paths. `admin.py`, serializers, one migration and two management commands are separate data entry and inspection surfaces. |
| UI and APIs | `server/server/urls.py` mounts admin and API. `server/api/urls.py` registers nine resource sets plus auth, trigger, summary, trend, export, fallback and GEE views. React Router controls navigation. Axios polls runs. Leaflet and Recharts render several products with different semantics. |
| Deployment | Django settings select MySQL and Token/Session authentication. WSGI and ASGI entry modules exist. Vite serves a separate frontend. Operational dependencies include network services, optional local inference, Earth Engine identity, and optional SMS. No checked-in production deployment or workflow scheduler was found. |

For module-level dependencies see [environment.json](environment.json) and symbols with source lines in [inventory.csv](inventory.csv). The most consequential coupling is bidirectional at runtime. The web service imports the scientific modules while the scientific inventory loader adjusts the Python import path and initializes Django. I observed no fatal import cycle during isolated startup. This coupling makes even a demo sensitive to database state.

## 3. Scientific validity assessment

There are four distinct questions. Each needs its own reference measurement and failure state.

| Question | Current proxy | Required evidence |
|---|---|---|
| Is a column enhancement unusual? | A regional or local standardized value, sometimes a count | Quality-screened residual relative to a temporally and meteorologically credible background, with support and uncertainty |
| Is it an emitting event? | A threshold, then a catalog search or simulation | A time-related plume observation, coverage record and independent confirmation or negative verification |
| Which source is responsible? | Nearest known facility | A verified source location, wind-consistent geometry, competing hypotheses and an explicit unknown outcome |
| What was emitted, for how long and under what rule? | Provider or generated rate, continuous annualization and text rules | Traceable rate and uncertainty, duration evidence, exact applicable rule and reviewer decision |

**A regional screen can be useful for prioritizing follow-up.** An elevated dry-air methane column integrates contributions along the atmospheric path. A period-mean high value can result from background gradients, transported methane, distributed sources, seasonal land use, persistent retrieval bias or combinations of these. A short release can disappear in the mean. No control in the detector separates agriculture, wetlands, livestock, waste, coal, oil and gas, or transported pollution. There is no empirical probability of detection as a function of flux, wind and coverage.

**The central measurement mismatch is dimensional.** The GEE path selects a dry-air column mixing ratio, treated by the app as ppb. The Gaussian model returns local mass concentration in kg/m³. The catalog parser consumes a rate presumed to be kg/h. Converting kg/h to kg/s is correct for the forward model. That arithmetic cannot create observed column enhancements. A physically comparable forward prediction would need a vertical profile or integration, dry-air normalization, background subtraction, appropriate retrieval sensitivity, footprint averaging, acquisition geometry and error covariance. Alternatively the system could preserve the provider's rate as a provider product without claiming independent inversion.

**The reporting chain amplifies uncertainty into apparent certainty.** Eleven of 14 local Markdown files disclose synthetic plume evidence in their tables. Three identify CarbonMapper, of which one is associated with a DEMO site and two have the same OSM identifier, date and rate. Across all files there are ten distinct plume ID strings. IDs can repeat across runs, so this is not an event count. One OSM example labels an office and a synthetic plume. Another associates a park-like name with an unknown operator at 2,514 m and low confidence. The place text and hard-coded India context merit jurisdiction review. No ground truth or country boundary was available to resolve either attribution. These are artifacts of the output process, never evidence against the named parties.

The agent's template uses rate thresholds of 25, 100 and 500 kg/h and fixed legal context. No cited applicability test ties the numerical threshold to a site-specific obligation. A rate of 100 kg/h maintained for one hour gives 0.1 t, versus 876 t over 8,760 hours. Duration drives that difference. A factor of 80 is labeled GWP-20 but has no versioned source-type or reporting framework selection. The outputs should be retained as unverified drafts. This review does not determine regulatory compliance.

## 4. Machine learning and model assessment

**No trained methane detector was found.** The tracked `models/` directory contains two CSVs and two GeoTIFFs. No model weights, labeled event corpus, training pipeline, train/validation/test partition, model card or held-out predictions were present. Installed ML packages do not establish that supervised learning occurs. Overfitting by epoch, class weighting, data augmentation, classifier calibration, transfer learning and checkpoint reproducibility therefore cannot be measured here. Identifiable risks are selection bias, synthetic dependence, model misspecification and unvalidated text generation.

### What is actually fitted

`GaussianPlumeModel` uses double-precision tensors, positive Q via log parameterization, trainable horizontal offsets, fixed source height, a reflected Gaussian vertical term and class-specific power-law widths. The downwind mask is a sigmoid. Dispersion distance is floored at 10 m and wind at 0.5 m/s. The equations assume pre-aligned wind coordinates and a steady, simplified dispersion field. The coefficient table and its validity range have no in-repository calibration against the intended terrain or instruments. The simulator uses source (0,0), ground receptors and clipped additive Gaussian noise proportional to the peak. It seeds geometry and noise from the target, speed and height. Changing the rate also changes the experiment.

`PlumeInverter` estimates a starting rate from peak concentration, scales observations and predictions by the same observed maximum during optimization, minimizes ordinary MSE with Adam and a plateau scheduler, then optionally refines with L-BFGS. The peak initialization omits lateral and reflected vertical terms and uses receptor x as downwind distance. This is a heuristic. The optimizer is allowed to absorb dispersion errors by moving the source. Convergence tests relative change in loss, not identifiability, physical validity or predictive accuracy. Clipping noisy values at zero produces a positive floor away from the plume. Treating them as independent unbiased residuals is a poor match to this generator.

The [forward controls](checks.json) passed. At 1 km, class D, 0.01 kg/s, 3 m/s, height 5 m and ground centerline, the analytic result and implementation agree at 2.20282 × 10⁻⁷ kg/m³. Symmetric crosswind locations match, doubling wind halves concentration, and far-upwind output is zero. These are checks of the chosen formula only.

### Where apparent accuracy comes from

- **Inverse crime.** The same forward-model family, known initial source neighborhood and supplied rate produce the test observations. External catalog rates used as synthetic truth carry their own unverified errors. Even a perfect fit would recover the input to a simulator.
- **Selection.** Only the highest-rate matched plumes reach inversion and fewer reach reporting. Misses, unmatched candidates, clouded scenes and competing sites never enter those error metrics. Demo plume generation samples with replacement from the candidate locations.
- **Inventory leakage.** The demo generator allocates sites around detected or catalog locations and randomly assigns operators. This creates signal-dependent evaluation labels. The supplied CSV does not exactly reproduce the offline regeneration. Its historical generation settings are unknown.
- **Provider models.** The report generator is template logic plus optional model calls. It does not perform a trained verification task. Temperatures and provider choices do not establish determinism. Only seven local reports contain a detailed LLM heading and one contains the owner-intelligence heading. Headings cannot authenticate a model call or its sources. No checkpoint was accessed. Factuality, entity matching, source entailment and safe refusal remain unevaluated.

## 5. Geospatial and environmental assessment

### Bundled data and alignment

The [observations](observations.json) and [secondary checks](checks.json) give the following independent measurements.

| Property | Result | Interpretation |
|---|---|---|
| CSV | 171 unique point coordinates and grid cells, no points outside the configured rectangle. Longitude 69.259–95.329°, latitude 9.872–31.420°. All labels 1. | Geographic inclusion in a rectangle says nothing about national membership or source class. There is no denominator of observed negatives. |
| Counts | 74 ones, median 2, 85th percentile 8, mean 7.006, sample SD 20.294, maximum 163. Five largest account for 47.0% of total count. | Strong right skew. Sigma does not have a Gaussian false-alarm interpretation. Count could reflect spatial extent or observation support. No generating definition establishes recurrence. |
| Both rasters | Single-band, EPSG 4326, 324 columns × 295 rows, same north-up affine, 0.08983153° cell width and height, bounds 68.0923–97.1977° E and 6.7374–33.2377° N. | Aligned with each other, smaller than the configured AOI. About 10 km north–south and 8.4–9.9 km east–west depending on latitude. Grid spacing does not establish native instrument resolution. |
| Continuous raster | 31,151 finite of 95,580, 64,429 NaNs. Finite range 1744.61–1968.31, mean 1923.63. 170/171 points finite. | The metadata declares no nodata and the mask admits all cells. Values are numerically plausible as columns. Unit metadata, export period and retrieval eligibility are absent. |
| Binary raster | 522 positive pixels, all finite in continuous layer. Lowest positive 1951.0295 and highest finite negative 1951.0154. 104 four-connected or 91 eight-connected regions. | Consistent with a value cutoff in that narrow gap. No proof of the generating method. Zero can also mean no valid continuous observation. |
| Point sampling | 53/171 points on positive pixels, including four of the five highest counts. Pearson r ≈ 0.191 between count and the continuous field at 170 finite cells. | Descriptive alignment check. No independent labels, no significance claim. Count cannot simply be read as concentration. |

Indexing used longitude as x, latitude as y and the containing cell. No interpolation or reprojection was needed for the supplied grids. The point result does **not** prove a registration fault. Different dates, centroid definitions, native grids or export operations could explain it. The absence of a transformation record prevents adjudication. Do not bilinearly resample the binary mask. For continuous products preserve valid-area support and quantify the effect of aggregation. Use a metric or geodesic method for distances and an equal-area method for regional mass or area comparisons.

### Live workflow and mapping

1. The screening client builds a 30-day mean, reduces the AOI at 10 km and samples masked anomalies with a 500-pixel request. It retains neither a valid-observation denominator nor a time series. It does not establish that the sample covers all eligible pixels. An initialization failure may prompt authentication. A reduction or sampling failure may load a geographically unrelated India CSV. Missing regional statistics can return an empty frame. No-data and negative evidence require different handling.
2. The detector uses an artificial integer count equal to clipped 30 times regional z, cast to integer. It then recomputes a mean and sample SD over selected values. The [seven-point fixture](observations.json) used a regional mean of 1800 and SD 10, with input values from 1816 to 1880. The 1880 point, originally 8 SD above mean, became 200 and scored 1.994 on rescreening. No candidate passed 2. This demonstrates a possible failure, without estimating its prevalence.
3. The separate map service samples a mean field, estimates its own population SD and keeps values at z ≥ 0.5 with severity cutoffs 2 and 3. Company analysis uses a local radius, hence a different reference population. Changing radius, coverage or spatial autocorrelation can change the classification of an unchanged pixel. The map sets the detected date to the window end. The seven-day overlay can carry markers from another selected period.
4. The catalog query uses the entire AOI and a year. It has no enforced candidate footprint or overpass-time match, no pagination loop and no demonstrated upstream property/unit contract. The parser computes a simple mean of polygon vertices when location properties are missing. Closing vertices can bias the result and a plume polygon center need not be the origin. In a one-degree square fixture this changed both coordinates by 0.1° relative to the planar center, already larger than the default 5 km radius.
5. Haversine gives 111.195 km per equatorial degree in the local test. Its arithmetic is a small concern compared with which points it connects. A 5 km cutoff is unrelated to individual source uncertainty. The OSM importer uses node coordinates or feature centers, steel product/name filters and brand fragments. It does not validate national polygons or ownership. A nearby landfill, wetland, coal operation or pipeline may never enter the inventory. Simultaneous and upwind alternatives are not modeled.

### Attribution sensitivity

With the same five synthetic plumes at 2σ and 5 km, the default no-database branch generated 122 sites and matched one plume at 4,518 m. Explicitly loading the shipped 55-site file matched **zero**. Running the offline generator for another 55 sites matched **all five**. A separate controlled call to the placement helper with three dummy operator choices gave a mean nearest distance of 421.3 m, and four surviving at a 500 m cutoff. This last mean pertains to the controlled helper study, not the shipped inventory. These interventions change candidate coverage without changing emitter truth. None estimates real location accuracy.

## 6. Statistical and experimental assessment

### Reproduction of examples

| Test | Rows | Candidates | Tasks | Plumes | Joined | Mean matched distance | Solver absolute percentage errors | Reports |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| Local overview example, lines 107–115 | 1,281 | ~29 | ~15 | ~29 | ~18 | ~850 m | mean ~5–40% | 3 |
| Isolated CLI, code default 2σ | 171 | 5 | 5 | 5 | 1 | 4,518 m | 30.26% | 1 |
| Isolated CLI, local 0.1σ | 171 | 22 | 15 | 22 | 2 | 3,386.2 m | 22.84%, 33.13% | 2 |

Both runs used the bundled CSV, synthetic no-DB inventory, radius 5 km and disconnected model and file sinks. The historical example lacks a dataset digest, inventory snapshot and run record. This is a failure to reproduce it from this checkout, not proof that it never ran. The server README's change from 64.63% to approximately 40% likewise lacks paired historical inputs and raw predictions. Its stated parameters differ from the current implementation. The code prints a mean of absolute percentage errors under the label “mean error.” That number supplies neither sign nor an error rate for detection.

[Threshold sweep](thresholds.csv) over the 171 points gave 27, 22, 12, 7, 5, 5, 5, 4 and 3 flags at 0, 0.1, 0.5, 1, 1.5, 2, 2.5, 3 and 4σ. The 2σ threshold is 47.593. At 4σ, one critical-priority row was below the tasking threshold. The fixed task cap and resampling mean downstream samples change with threshold. Treat the sweep as sensitivity analysis, not a performance curve.

### 80 controlled fits

Each row represents ten rates from 10 to 1,000 kg/h. C and D are dispersion class labels. The CLI and API names indicate receptor and noise settings. These are direct solver calls with controlled wind and class, not end-to-end field trials. D at 3 m/s is a matched-model control. The wind helper normally assigns C at that speed.

| Generator → fit | Receptors | Peak noise | Mean absolute % error | Median | Worst | Truth in reported interval |
|---|---:|---:|---:|---:|---:|---:|
| CLI D → D | 200 | 5% | 7.96 | 5.13 | 31.37 | 10/10 |
| CLI C → D | 200 | 5% | 22.97 | 27.20 | 34.90 | 4/10 |
| API D → D | 500 | 2% | 3.04 | 2.54 | 14.90 | 10/10 |
| API C → D | 500 | 2% | 25.26 | 25.44 | 38.88 | 4/10 |
| Matched C → C | 500 | 2% | 2.32 | 1.36 | 7.47 | 10/10 |
| D → D, fitted wind 4.5 instead of 3 m/s | 500 | 2% | 51.99 | 50.05 | 72.35 | 0/10 |
| D → D, higher noise | 500 | 15% | 48.58 | 27.84 | 242.04 | 6/10 |
| D → D, noiseless | 500 | 0 | 0.031 | 0 | 0.24 | 10/10 |

[Per-fit file](fits.csv). All 80 returned converged. All 80 intervals equaled ±30% to stored precision. The interval code receives scaled observations but compares raw predictions against them. Even after fixing this, inverse curvature of a scalar MSE omits noise variance, joint source uncertainty, correlated residuals and transport uncertainty. The supplied alpha argument is unused. The display worker independently substitutes another interval. Neither is a demonstrated 95% procedure.

### 90 additional fits with paired random layouts

The project seeds observations from target parameters. Repeating the same rate and wind simply repeats the field. I varied 30 independent pseudorandom layouts and noise draws, keeping the equations, 500 receptors, 2% peak noise, 100 kg/h and 3 m/s fixed. Each layout was shared by the three experiments. The baseline uses a known origin and the same assumed class and wind. With unit-rate forward vector h and observations y, its fitted rate is max(0, hᵀy / hᵀh).

| Generated → fitted | Mean APE ± sample SD, pp | Median APE | Average signed error, kg/h | Median source offset | Coverage | Fixed-origin mean APE |
|---|---:|---:|---:|---:|---:|---:|
| D → D | 2.38 ± 3.50 | 1.43% | +1.68 | 1.10 m | 30/30 | 1.19% |
| C → C | 2.82 ± 4.05 | 1.52% | +2.17 | 1.71 m | 30/30 | 1.20% |
| C → D | 23.06 ± 7.20 | 24.30% | −23.06 | 52.92 m | 12/30 | 33.65% |

[Replicate data](replicates.csv) · [Summary calculations](checks.json). A paired percentile bootstrap over layouts, 10,000 resamples with seed 72, gives a **20.24 percentage point** increase in mean APE for C → D versus C → C, conditional 95% interval **16.72–23.46**. All fits converged. The mismatch effect is clear within this generator. The interval concerns the mean difference over these layouts only. It says nothing about geographical transfer. Known-origin least squares has extra information and is a diagnostic baseline. Its worse mismatch performance alongside a shifted optimized origin suggests that adjusting position can compensate for a wrong dispersion model.

### Failure controls and limits

Constant counts produced no flags, empty input returned an empty list, and missing counts raised an exception. Zero concentrations yielded 35.9997 kg/h, converged, and an interval extending to about 1.87 × 10²⁵ kg/h. One NaN propagated through a fit. A ten-step budget raised an unbound-variable error. Missing STAC properties became apparently good measurements and a null geometry raised an exception. See [invalid cases](observations.json).

The repository cannot identify sensitivity, specificity, F1, calibration, plume detection limits or a field error distribution. There are no independently adjudicated negative opportunities, no exposure denominator and no sampled near-misses. A one-class column is not a binary truth set. No field significance test or accuracy interval is justified from the 171 rows. Random pixel splits would leak nearby conditions, repeated facilities and overlapping time windows.

## 7. Security vulnerability report and control assessment

**Disposition — application-level controls are insufficient for shared operational use.** The confirmed findings are policy declarations and local behavior. No deployed service was tested, no credentials were used and no exploitability, external access or compromise is claimed. Risk assumes the planned multi-user system is reachable by its intended clients. A separate gateway could change exposure. It would require its own evidence.

| Control family | Evidence and interpretation | Required assurance |
|---|---|---|
| Authorize reads, updates, administration and jobs | R06, R29. DRF defaults require identity, but every domain resource set declares AllowAny, as do the trigger and several read services. Full resource actions share that declaration. UI routes check local token presence. No ownership boundary was evident in the domain schema. | Deny unassigned privileges at the application layer. Establish viewer, operator, reviewer and administrator capabilities. Keep approved public projections separate. Enforce object-level policies and test the matrix in an isolated test tenant. |
| Session, token, browser and CSRF policy | Password validation and Django user creation are present. Client sends Bearer while the installed DRF scheme expects Token. Logout clears local storage. CSRF middleware, session authentication, CORS allowlist, secure cookies and HSTS outside debug are positive controls. They do not confer resource authorization. | Resolve the authentication contract before enabling stricter permissions. Specify credential lifetime, invalidation, secure browser storage and session CSRF testing. Validate trusted origins and TLS termination per environment. No CSRF exploit claimed. |
| Provider calls, abuse limits and availability | R08, R27, R30, R35, R41. Generic 100 anonymous and 1,000 user requests/hour are configured. No demonstrated shared quota accounting, per-job budgets or durable outbox. A single job can fan out to several providers. SMS has a cap of ten individual messages and one overflow summary with retries. | Bound work and egress independently of HTTP rate. Require purpose, approval, idempotency and cost limits. Limit query extents and sample counts. No stress test was performed. |
| Secrets, errors and personal data | R27, R33. Environment files are ignored. No commits for the three exact environment paths were found in available local refs. Smoke code prints token portions, SMS code logs recipient and message ID, and raw errors can enter run records. Search prompts may send names, locations and regulatory questions outside the organization. | Minimize and redact at source. Separate diagnostics from user records. Use managed secret delivery and least privilege. Define retention, recipient authorization, revocation and evidence-access logging. History-path checks do not certify absence of secrets elsewhere. |
| Outputs, files and input handling | R15, R24, R28, R35. Reports use ReactMarkdown with GFM. No raw HTML plugin was evident in that view. Provider text, web links and metadata remain untrusted. CLI constructs a file name from a report ID containing a business identifier. No general upload service was evident. | Use opaque server-generated storage names, verify containment, avoid overwrites, constrain links and remote media, sanitize at each output context, validate all import schemas and restrict writable directories. No file traversal or script execution was demonstrated. |
| Database, commands, network and deserialization | Examined flows use Django ORM, structured JSON, CSV, raster readers and configured service URLs. No clear application flow for raw user SQL, command execution, arbitrary URL fetching, user-supplied checkpoint loading, pickle ingestion or temporary upload processing was identified in the traced paths. | Keep parameterized ORM operations, fixed provider destinations, bounded responses, provenance validation and safe formats. Treat external links and provider content as untrusted. These observations are not negative penetration-test results. |
| Model and data integrity | R03, R06, R17, R28, R40. Facility records and catalog defaults directly affect assignments. Unreviewed search text can influence drafted claims. No local supervised retraining, inference weights endpoint or shipped checkpoint was found. | Quarantine external inputs, sign or hash approved snapshots, segregate synthetic runs, constrain generated fields and benchmark groundedness. Model poisoning, extraction, adversarial manipulation and training-corpus contamination were not demonstrated. Provider training and model custody are outside the supplied evidence. |
| Dependency assurance | Package and version inventory exists for this audit. No current offline vulnerability feed or attested build was established. | Compare the exact production dependency tree, native libraries, model runtime and OS against an approved dated advisory database. Record disposition, evidence of fixes and retest. No CVE count or clean bill of health is warranted. |

**Security hold points.** Before enabling shared writes, require automated policy tests and append-only scientific products. Before any external delivery, require a verified event, reviewed recipient and mode-specific denial tests. Before ingesting new sites or model outputs, require provenance and rejection logging. These measures protect the scientific record as well as the service.

## 8. Software engineering assessment

### Controlled persistence replay

I applied the supplied migrations in memory and ran the actual seed command and background worker synchronously. The fixture deliberately placed three fictitious facilities at synthetic plume locations to exercise downstream code. It forced an empty catalog, supplied the same local input frame to the live branch, fixed wind, stubbed outbound integrations, and ran demo twice. This is a stress on identity and state consistency, not a measure of actual match rates.

| Recorded outcome | First, simulated live branch | Second, demo | Third, demo |
|---|---:|---:|---:|
| Status | completed | completed | completed |
| Announced candidate / plume / attribution / report counts | 5 / 5 / 5 / 3 | 5 / 5 / 5 / 3 | 5 / 5 / 5 / 3 |
| Linked detections / plumes / tasks | 171 / 5 / 5 | 0 / 0 / 0 | 0 / 0 / 0 |
| Attribution references to other runs' plumes | 0 | 5 | 5 |
| Solver returns / stored inversion rows | 5 / 0 | 5 / 0 | 5 / 0 |
| Reports linked on completion / after all runs | 2 / 0 | 2 / 0 | 2 / 2 |
| Intercepted SMS attempts | 5 | 5 | 5 |
| Actual mean absolute percentage error | 19.902% | 19.902% | 19.902% |
| Printed mean error | 14.69% | 16.93% | 15.35% |

The seed wrote 171 hotspots keyed by `system:index`. The worker requested `system_index`, fell back to a row number and created another 171. Its separate severity procedure disagreed on 56 rows. The fallback heatmap then contained 342 raw points, 171 scored points and 5 plumes. This is exactly 518 contributions, many derived from the same inputs. The chart recorded 2,125.02 as a monthly value by summing the same 708.34 kg/h three times.

The first storage call in the inversion helper accesses nonexistent latitude and longitude fields before invoking the solver. Its broad exception handler continues. The second loop uses correct fields, computes results and prints substitutes. This explains why a completed run can have detailed logs and an empty accuracy collection at once. Repairing only the field names would also cause duplicated optimization work. The worker should compute, validate, commit and render from a single result.

### Engineering constraints

- **Data ownership.** Per-stage saves and broad conflict suppression permit partial history. Local IDs recur and global keys collide. Some parents are nullable and absent. Dashboard aggregation ignores run mode and completeness. Report identity is date plus facility, so multiple events and reruns overwrite prior evidence. The default ordering of a later facility lookup can lose the original top-ten ranking.
- **API and UI.** The full run serializer nests detections, plumes, attributions and reports, but omits task and inversion collections. It is also the polling response. Page-number pagination normally returns 50 objects. Client unwrapping discards continuation metadata. A nearby helper sends a radius parameter with a different name. Alert severity and case progress use inconsistent vocabularies. Local read and dismiss state is browser-local. Map markers default to low risk even when no estimate is available.
- **Reliability.** A broad LLM exception can coexist with completed status. Rejected or skipped rows are not consistently counted. Storage through a daemon thread provides no restart guarantees. Earth Engine initialization can prompt interactively. Timeout wrappers stop waiting but do not ensure underlying work stops. The retry helper changes library-wide state before early returns.
- **Maintainability.** The view module exceeds 1,800 lines and contains application orchestration, formatting, aggregation, persistence and integration policy. Duplicated thresholds, timing and definitions diverge. Dataclasses provide useful seams, but type comments, optional errors and fallback data formats drift. Report generation performs another inventory lookup. There is no single validated run contract.
- **Scale.** The join performs P × F scalar distance evaluations. For 50 plumes and 100,000 sites that is five million distance calculations per run, an illustrative count, not a measured latency. Whole-table lists, unbounded GeoJSON and multiple fallback arrays grow with history, with extra ORM reads per match. Use indexed candidate retrieval followed by exact distances, bounded spatial views and batch queries if scale justifies them. The largest numerical risk is model validity, not a shortage of GPU compute.

## 9. Infrastructure and deployment assessment

| Check | Result | Boundary |
|---|---|---|
| Python | All 44 tracked Python files compiled. Python 3.11.9 met all 23 direct minimum versions. The default Python 3.14 environment lacked key server and service dependencies. | No fresh install. The shared 3.11 environment's pip check reported ten conflicts from other installed packages. This does not establish ten application conflicts. |
| Geospatial runtime | The 3.11 Rasterio install initially found an incompatible PROJ database. The audit set process-local PROJ_DATA to Rasterio's packaged data and verified EPSG 4326. | No configuration or installation was changed. Native dependency resolution is a reproducibility concern. |
| Django | 5.2.10 and DRF 3.16.1. Deployment checks returned no issues under the isolated settings. Test discovery ran zero tests. Migration dry run proposed changes to priority validators and inversion attribution. | No MySQL connection or live server. The checked-in migration creates a required cascading relationship while the model allows a nullable SET_NULL relationship. SQLite behavior does not guarantee MySQL equivalence. |
| Frontend | Node 24.11.0, Vite 7.3.1. All 20 direct installed versions matched the lock. 329 lock entries have integrity data. Production transformation succeeded for 3,139 modules. JS 1,250,122 bytes and CSS 77,662 bytes before transport compression. | In-memory build from existing dependencies. Browser data age warning. No clean npm install, browser interaction, TLS, cross-origin or visual verification. |
| Physics | Torch 2.5.1+cu121 on CPU with one thread for tests. No GPU execution required for the checked paths. | No GPU validation, memory profiling, concurrent benchmark or provider model load. The code creates CPU double tensors. GPU provisioning has no demonstrated necessity for these small fits. |
| Storage and recovery | Four bundled files total 336,832 bytes. Reports and database histories can grow with executions. One migration and management commands exist. | No production storage inventory, capacity model, restore exercise or verified backups. A clear-before-fetch path risks losing prior related records. |

**Clean deployment is unproven.** The README's root environment guidance differs from the split loaders. The local scientific environment specifies 0.1σ, while the class default is 2σ. In the CLI, the flag wins regardless of the demo environment variable. The server requires provisioned DB settings and a Django key. The default frontend port is 3000 while the server's default allowlist gives 5173. The client defaults to HTTP localhost and production settings redirect to HTTPS. The documented Gunicorn command needs a suitable platform and an undeclared package. There is no checked-in container, Python lock, repeatable infrastructure definition or CI deployment test. A container is optional. A repeatable build, migration, identity and recovery procedure is essential.

Recommended minimum run evidence includes code and dependency hashes, platform and native library versions, redacted effective settings, input granule and inventory versions, timestamps in UTC, footprint and unit metadata, QA policy, model and prompt version, seed, stage counts and rejection causes, output digests and approval history. Preserve it alongside a backup with tested recovery objectives. A Git commit alone omits local documentation, generated reports and environment-dependent behavior.

## 10. Root cause analysis

| Initiating design choice | Propagation | Observable harm | First effective intervention |
|---|---|---|---|
| A successful demonstration always needs plausible data | Acquisition errors or no coverage become simulation, then mode is stored as provenance | Simulated evidence survives into real-looking records and reports | Make provenance a required type, forbid synthetic inputs at operational sinks and allow explicit no-result states |
| One variable name represents several quantities | Count becomes relative score, heatmap intensity and estimated concentration. Rates become annual mass and monthly chart totals | Unrelated quantities appear comparable | Enforce units, support and time semantics at API and storage boundaries |
| No independent reference design | Simulation supplies target, model family and often sites. Selection retains easiest or largest events | Optimistic or uninterpretable performance and unjustified confidence | Freeze independent labels, inventories and holdouts before tuning |
| Each surface computes its own answer | Worker duplicates computation, substitutes display metrics and ignores persistence errors | Logs, API and reports disagree despite success | Compute once, commit typed records, reconcile counts, render only committed results |
| Run and event identity are conflated | Local enumeration collides, global first match reuses old records and reports upsert by day | Historical contamination, duplicate trends and lost reports | Immutable observations with run-membership tables and append-only revisions |
| Reading, running and publishing share access policy | Public defaults on operational views combine with external delivery and unreviewed text | Potential unauthorized effects and disclosure if deployed | Separate reader, job, write and approval roles and enforce delivery policy independently |

## 11. Prioritized risk register

The [issue register](issue-register.md) gives exact locations, evidence, root cause, consequences, reproduction procedure, confidence and remediation for every entry. [CSV](issue-register.csv) supports filtering. Priority combines severity, immediate consequences and dependencies.

| Sequence | Entries | Required outcome |
|---|---|---|
| P0 · contain before further external use | R01–R10, R21–R22, R27 | Prevent release of unsupported claims, disable external effects and mutable public access, preserve existing records for reconciliation. Remove substituted metrics and enforce provenance and unit guards. |
| P1 · before a monitored pilot | R11–R20, R23–R26, R28–R36, R39–R40 | Establish observation validity, inventory independence, model controls, reliable identity, tested deployment and authenticated state management. |
| P2 · before scale or benchmark publication | R37–R38, R41–R44 | Harden edge handling, unify orchestration, verify query costs, ordering and reproducibility of examples. |
| P3 · maintenance and regression assets | R45–R46 | Clarify dormant paths and preserve verified formula checks. |

Containment should include marking existing artifacts as unverified and preventing downstream use until a lineage review can separate simulation, duplicates and unsupported identities. Do not destroy the evidence. No such changes were made in this audit.

## 12. Missing experiments and validation requirements

**Pre-register the endpoint.** Distinguish a quality-eligible observation opportunity, a regional anomaly, an independently confirmed methane plume, an identified source, a quantified rate and a reviewed case. Define the minimum relevant rate and duration, required lead time, maximum false-alert burden and acceptable attribution harm with the end users before examining holdout results. The repository provides no defensible operational cutoffs for these decisions.

| Study | Design and comparison | What would falsify the intended claim |
|---|---|---|
| 1. Detection under real coverage | Sample eligible and ineligible passes across states, seasons, source types and operating conditions. Include independent controlled releases, measured non-release periods, non-industrial high columns and sites with no listed infrastructure. Blind adjudicators to system scores. Verify a probability sample of unflagged cases as well as flags. | Sensitivity is poor near the decision threshold, verification bias explains apparent precision, or clouds and sampling leave unacceptable surveillance gaps. |
| 2. Spatial and temporal transfer | Group repeated scenes by event and facility. Hold out contiguous regions with buffers informed by footprint and transport, then a later nonoverlapping season or year. Freeze inventory and background estimates as of prediction time. Keep the final region and period untouched during tuning. | Performance collapses outside familiar sites, seasons or regions, or disappears when time leakage is removed. |
| 3. Detector ablation | On identical observation opportunities compare simple area thresholds, a local seasonal median/MAD baseline, upwind background residuals and the current double filter. Vary aggregation window, scale, QA, wind and land-use controls one at a time. Include a catalog-only baseline for the entire pipeline. | The extra screening stages add no independently confirmed events at a fixed follow-up budget, or degrade recall relative to the baseline. |
| 4. Source attribution | Use known source coordinates withheld from fitting, independently curated competing inventories and plausible decoys. Test facility density, wind direction errors, unknown sources, overlapping plumes, sector mismatch and perturbed geolocation. Compare nearest, wind-aware and abstaining methods. | Shuffled or dense decoys perform similarly, or high-confidence predictions fail at an unacceptable rate. |
| 5. Flux validation | Validate a provider-only product and any independent inversion separately against calibrated releases or time-matched independent measurements. Include no-release controls, intermittency and detection-limit cases. Simulate with different transport physics and a satellite observation operator. Compare conditional linear least squares and appropriate plume mass or cross-section methods under their valid regimes. | Bias, missed releases or insufficient interval coverage persists outside matched simulations, or the proposed solver cannot beat a simpler baseline under comparable information. |
| 6. Operational uncertainty | Sample wind speed, direction, stability, release height, retrieval bias, correlated noise, background, pixel footprint, cloud gaps and missing inventory. Include repeated measurements, unresolved near-zero signals and abrupt shifts. | The system remains confident on invalid inputs, interval coverage depends strongly on unsupported assumptions, or results change materially without a quality warning. |
| 7. Reporting and process safety | Blind reviewers compare generated text to source records, correct entity, units and applicable rules. Include ambiguous names, missing citations, synthetic cases, provider outages, stale observations and conflicting sources. Compare deterministic templates with each model version. | A synthetic or unreviewed event produces an external notification or definitive accusation. A factual claim cannot be traced to approved evidence. |
| 8. Engineering acceptance | Isolated MySQL contract tests, concurrent replay, duplicate grants, worker restart, rollback and restored backups, offline provider fixtures, UI/API parity, authorization matrix and controlled capacity testing. | A committed run references foreign data unexpectedly, loses history, sends twice, appears successful after required failures or exceeds the agreed latency and resource budgets. |

**Analysis plan.** Report the total number of passes, fraction with eligible coverage, observed area-time, flagged fraction, independent reference availability, unverified fraction and missed-event estimates. Distinguish no pass, no usable retrieval, below detection, confirmed negative and unknown. Report precision–recall curves, sensitivity by true rate and wind, false alerts per monitored site-month and time to detection. If verification is sampled, account for inclusion probabilities. For attribution, report top-one correctness, unknown-source rejection, distance to independently surveyed source, calibrated reliability and risk versus abstention. For rate, report signed bias, MAE and RMSE in kg/h, medians and tail quantiles, interval widths and conditional coverage. Treat zero rates separately. Use relative or log errors only on defensibly positive references.

Use paired comparisons on the same held-out opportunities, with bootstrap resampling by independent site/event and time blocks, not by pixel. Predefine primary metrics and account for repeated comparisons. Choose sample size from the minimum relevant difference, target precision, expected prevalence and cluster dependence. As an illustration, a simple independent-proportion approximation at p = 0.90 and ±0.05 half-width requires about 139 independent reference positives for a 95% sensitivity estimate. It requires more under clustering, dropouts and subgroup reporting. This is a planning illustration, not a sufficient sample for the complete project. Evaluate calibration only on independently labeled data and reserve an untouched final test set.

### Research references for the review committee

External retrieval was explicitly excluded. These are bibliographic starting points from established literature, **not sources checked online in this audit**. The measured findings above come from the workspace and controlled tests. Verify exact product versions, retrieval requirements and jurisdictional rules before relying on them.

- Jacob et al. (2022), [Quantifying methane emissions from the global scale down to point sources using satellite observations of atmospheric methane](https://doi.org/10.5194/acp-22-9617-2022). Background for the distinction between regional mapping and point-source quantification.
- Varon et al. (2018), [Quantifying methane point sources from fine-scale satellite observations of atmospheric methane plumes](https://doi.org/10.5194/amt-11-5673-2018). Relevant to wind uncertainty and plume mass and cross-sectional baselines.
- Lorente et al. (2021), [Methane retrieved from TROPOMI: improvement of the data product and validation of the first 2 years of measurements](https://doi.org/10.5194/amt-14-665-2021). Retrieval validation and surface-related biases.
- Roberts et al. (2017), [Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure](https://doi.org/10.1111/ecog.02881). Rationale for blocked validation.
- IPCC AR6 Working Group I (2021), [Chapter 7, Table 7.15](https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-7/). A reference for choosing and documenting the time horizon and methane type for climate metrics.

## 13. Recommended architecture

Preserve the parts that already support testing, especially small data adapters, typed result structures, the forward equation and map components. The essential redesign is to split measured observations, simulation and decisions into explicit paths.

```mermaid
flowchart LR
  P[Versioned provider records] --> V[Schema, units, QA and acquisition checks]
  V --> O[(Immutable observations and coverage)]
  V --> E[Rejected or unavailable with reason]
  O --> B[Background and screening]
  B --> M[Space-time matching and competing sources]
  O --> M
  F[Independent inventory snapshot] --> M
  M --> X[Unknown or ranked hypotheses]
  X --> Q[Provider rate or validated independent estimate]
  Q --> H[Evidence review and approval]
  H --> U[Approved reports and dashboard]
  H --> N[Deduplicated notification outbox]
  S[Synthetic fixtures] --> D[Isolated simulation store and labeled views]
```

1. **Define records and invariants first.** Separate acquisition ID, provider revision, footprint, event time, ingestion time, quality, units, uncertainty and source kind. A run references immutable inputs and a versioned inventory. Persist the association between each detection, task, observation, competing candidate, fit and report revision. Distinguish a source estimate from a model estimate and prohibit migration of synthetic records into observed tables or exports.
2. **Use one run implementation.** CLI and API should call the same capability-limited service. Inject providers, clock, data store, estimator and reporter. A run manifest specifies allowed integrations and versions. Failures must return explicit outcomes. A missing acquisition should produce an unavailable or awaiting-observation case. No silent replacement with a different product.
3. **Separate job control from evidence.** Admit bounded work, record heartbeats and retry only idempotent stages. Commit each stage with input and output counts. Allow completed, partial, failed and unavailable statuses according to defined criteria. Generate a compact progress response and serve detailed outputs separately.
4. **Separate evidence from language and action.** Only approved facts may reach a draft. Every quantitative statement needs a source ID, method, unit and time window. A reviewer resolves identity, confidence, applicable rule and intended audience. Notification delivery uses a separate audited outbox and explicit approval. A synthetic record must never trigger operational messaging.
5. **Make interfaces measurable.** Monitor observation coverage, fallback reasons, latency, rejection rates, unknown-source fraction, interval width, drift by region and sensor, duplicates, stage reconciliation, reviewer reversals and false alerts. Hold publication if validation inputs go stale or the operating distribution leaves the supported range.

## 14. Overall readiness

| Intended use | Decision | Exit condition |
|---|---|---|
| Isolated teaching and simulation | Conditional | Fictitious identifiers, conspicuous simulation labeling, blocked outbound effects and truthful numerical displays |
| Exploratory geospatial research | Limited | Versioned, quality-documented inputs and consistent product units, dates and provenance |
| Prospective detection pilot | Hold | Independent positive and negative verification, pre-registered operating points, transfer tests and complete coverage reporting |
| Facility attribution or emissions inventory | Hold | Validated event linkage, independent source truth, credible duration and rate uncertainty, explicit abstention and risk review |
| Shared production or regulatory use | Reject current revision | Resolve P0 items, complete P1 assurance, demonstrate authorization, recovery and monitoring, and obtain qualified scientific and jurisdiction-specific review |

**Bottom line.** The software demonstrates a sequence of analytics operations. The strongest empirical finding is how easily the same underlying input produces different claims through simulation, lookup choice, display substitution and persistence errors. Restoring truthful records and isolating simulations must come before optimizing the solver or scaling deployment.
