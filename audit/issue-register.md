# Methane Shadow Hunter | Issue register

[Audit report](REPORT.md) · [CSV register](issue-register.csv) · [Evidence and replay](REPRODUCE.md)

The 46 entries apply to revision `fb56c7f056162c877e3155e325a1149a343a9985` and the local evidence in the manifest. File paths are repository-relative. Reproduction scripts and JSON or CSV evidence are relative to this audit directory. A plus sign between locations separates references.

**Severity** follows the potential consequence for scientific validity, correctness or security. Critical indicates a fundamental failure or immediate threat, high a major issue, medium a significant weakness, low a minor issue and informational a useful observation. Confidence refers to the stated evidence. It does not estimate the chance of harm in an unknown deployment. A reproduced fixture demonstrates a possible result under the specified inputs. Confirmed code means source-level behavior. Conditional risks require additional circumstances.

**Priority** P0 requires containment before external use. P1 blocks a monitored pilot. P2 addresses reliability or scale before expansion or benchmark publication. P3 covers maintenance and regression opportunities. Entries remain open. No changes were applied.

| ID | Priority | Severity | Finding |
|---|---|---|---|
| [R01](#r01) | P0 | CRITICAL | Worker substitutes presentation numbers for results |
| [R02](#r02) | P0 | CRITICAL | Inversion regenerates its own observations from the answer |
| [R03](#r03) | P0 | CRITICAL | Live fallback creates apparently observed plumes |
| [R04](#r04) | P0 | CRITICAL | Nearest candidate presented as a confirmed responsible party |
| [R05](#r05) | P0 | CRITICAL | Unsubstantiated regulatory conclusions reach named reports |
| [R06](#r06) | P0 | CRITICAL | Declared authentication policy is overridden for mutable resources and computation |
| [R07](#r07) | P0 | CRITICAL | Run identity collisions silently corrupt historical relationships |
| [R08](#r08) | P0 | HIGH | Unverified candidates including demo repeats reach SMS dispatch |
| [R09](#r09) | P0 | HIGH | Worker loses inversion records and declares success |
| [R10](#r10) | P0 | HIGH | No support for marketed detection performance or scale |
| [R11](#r11) | P1 | HIGH | Live pseudo-counts are screened twice |
| [R12](#r12) | P1 | HIGH | Sampling and quality support cannot be reconstructed |
| [R13](#r13) | P1 | HIGH | CSV count and raster lineage are unresolved |
| [R14](#r14) | P1 | HIGH | Tasking is disconnected from the plume search |
| [R15](#r15) | P1 | HIGH | STAC defaults create false precision and biased locations |
| [R16](#r16) | P1 | HIGH | Steel name matches are treated as verified Indian source facilities |
| [R17](#r17) | P1 | HIGH | Demo facilities are generated around target signals |
| [R18](#r18) | P1 | HIGH | Wind timing, dispersion and stability mismatch |
| [R19](#r19) | P1 | HIGH | Nominal 95% intervals have no validated coverage |
| [R20](#r20) | P1 | HIGH | No signal can converge to a positive rate |
| [R21](#r21) | P0 | HIGH | Repeated instantaneous rates charted as monthly tonnes |
| [R22](#r22) | P0 | HIGH | Mixed proxies and mock values labeled methane concentration |
| [R23](#r23) | P1 | HIGH | Annual projections assume continuous emission |
| [R24](#r24) | P1 | HIGH | Same-day reports overwrite and lose evidence links |
| [R25](#r25) | P1 | HIGH | Raw identity and severity differ across entry points |
| [R26](#r26) | P1 | HIGH | Alerts and case states do not reflect evidence |
| [R27](#r27) | P0 | HIGH | Disabled LLM still invokes enrichment paths |
| [R28](#r28) | P1 | HIGH | Untrusted narratives lack evidence validation |
| [R29](#r29) | P1 | HIGH | Client and server token contracts differ |
| [R30](#r30) | P1 | HIGH | In-process jobs are not durable or cost bounded |
| [R31](#r31) | P1 | HIGH | Migration drift and unsafe inventory replacement |
| [R32](#r32) | P1 | HIGH | No executable project regression coverage found |
| [R33](#r33) | P1 | HIGH | Diagnostics include sensitive details |
| [R34](#r34) | P1 | MEDIUM | Partial result pages and inconsistent radius selection |
| [R35](#r35) | P1 | MEDIUM | Inconsistent numeric, date and bounds validation |
| [R36](#r36) | P1 | MEDIUM | Missing values not represented by loader sentinel |
| [R37](#r37) | P2 | MEDIUM | Short optimization budgets can raise an unbound variable |
| [R38](#r38) | P1 | MEDIUM | Zero-rate records can break formatted output |
| [R39](#r39) | P1 | HIGH | Clean installation and environments are not specified consistently |
| [R40](#r40) | P1 | MEDIUM | Python and model environments lack a reproducible lock |
| [R41](#r41) | P2 | MEDIUM | Global materialization and nested lookups scale with history |
| [R42](#r42) | P2 | MEDIUM | Independent orchestration and scoring paths drift |
| [R43](#r43) | P2 | MEDIUM | Notebook and benchmark documentation describe a different run |
| [R44](#r44) | P2 | MEDIUM | Top-emitter order and denominators are inconsistent |
| [R45](#r45) | P3 | LOW | Unreferenced helpers and tracked generated metadata complicate maintenance |
| [R46](#r46) | P3 | INFORMATIONAL | Basic coordinate and forward-equation checks pass |

## R01

**Worker substitutes presentation numbers for results**

CRITICAL · P0 · Research integrity · Reproduced · High confidence

`server/api/views.py:747-806`

| Field | Assessment |
|---|---|
| Evidence | Actual five-fit mean 19.902%. Three summaries printed 14.69%, 16.93%, 15.35%. Individual errors sampled in 12–18%, means separately in 14–17%. CI half-width 8% of target. Status always converged. |
| Root cause | Rendering computes fresh numbers independent of result objects. |
| Consequence | A failed or inaccurate solver can look successful in the run log. Historical console benchmarks cannot be trusted. |
| Check | worker.py, compare runs.actual and displayed. CLI is a separate path. |
| Remediation and acceptance | Remove replacements. One serialized result must drive all displays. Test failed, null and nonconverged runs and recompute every aggregate. |

## R02

**Inversion regenerates its own observations from the answer**

CRITICAL · P0 · Measurement · Reproduced · High confidence

`src/pipeline.py:390-410,448-453` · `server/api/views.py:750-780,1641-1676` · `src/plume/inversion.py:263-320`

| Field | Assessment |
|---|---|
| Evidence | The input rate divided by 3600 generates noisy ground receptors through the same model. STAC parsing supplies no observed concentration field. Reports consume original rates. |
| Root cause | The simulation test harness is also the operational estimator path. |
| Consequence | Circular recovery errors do not validate real flux or source location. The solver cannot independently corroborate the rate. |
| Check | Follow true_Q_kg_s in both callers. Compare replay.json to fits.csv. |
| Remediation and acceptance | Isolate simulations. Either report a traceable provider estimate with uncertainty or fit actual enhancements via a validated observation operator. Require independent release truth. |

## R03

**Live fallback creates apparently observed plumes**

CRITICAL · P0 · Provenance · Reproduced · High confidence

`src/data/carbonmapper.py:81-91,160-204` · `server/api/views.py:645-667,1603-1622` · `server/api/models.py:122-139`

| Field | Assessment |
|---|---|
| Evidence | With empty STAC, five SYN records were saved with is_synthetic false. Date, quality and uncertainty fields were not stored. |
| Root cause | Requested mode supplies provenance. Failure, empty coverage and parse failure share an empty list. |
| Consequence | Synthetic events enter observed history, totals and reports. No reliable retrospective separation by flag. |
| Check | worker.json, first run and synthetic_id_flag_false. |
| Remediation and acceptance | Fail closed. Distinguish absent, failed, rejected and simulated. Persist provider IDs, versions, quality, event time and lineage with per-row invariants. Block mixed publication. |

## R04

**Nearest candidate presented as a confirmed responsible party**

CRITICAL · P0 · Attribution · Confirmed code and outputs · High confidence

`src/fusion/spatial_join.py:54-103,128-154` · `src/agent/reporting_agent.py:280-321,348-380`

| Field | Assessment |
|---|---|
| Evidence | Nearest within radius is selected even without sector, operating state, transport or competing-source tests. Distance doubled as accuracy and confidence. Template asserts origin and active state. |
| Root cause | Proximity replaces source verification and no independent target is used. |
| Consequence | Misidentification of operators and misleading certainty. Unmatched plumes disappear from accuracy denominators. |
| Check | Compare report section 1 to section 4 and the three inventories in observations.json. |
| Remediation and acceptance | Emit ranked hypotheses plus unknown, require verified source coordinates, inventory coverage and independent review. Evaluate against held-out sources and decoys. |

## R05

**Unsubstantiated regulatory conclusions reach named reports**

CRITICAL · P0 · Reporting · Confirmed outputs · High confidence

`src/agent/reporting_agent.py:143-215,282-346` · `src/agent/tools.py:84-148` · `src/agent/prompts.py:20-87` · `reports/MSH-20260311-OSM-W1229047003.md:9-49`

| Field | Assessment |
|---|---|
| Evidence | Static India oil and gas context for every site. Template implies an exceedance over 100 kg/h without a corresponding applicable limit in the lookup. Eleven of 14 reports identify synthetic plumes. One pairs an OSM office label with simulation. |
| Root cause | No admissibility, jurisdiction, source authenticity or reviewer gate before publication. |
| Consequence | Unsubstantiated accusations, escalation and regulatory decisions. No conclusion about actual violations is possible. |
| Check | Review local Markdown evidence fields and compare rate branches to the regulation lookup. Do not distribute records. |
| Remediation and acceptance | Quarantine historical drafts, label simulations throughout, remove default culpability and require verified identity, binding rule, date, scope and human sign-off. |

## R06

**Declared authentication policy is overridden for mutable resources and computation**

CRITICAL · P0 · Access control · Confirmed configuration · High confidence

`server/server/settings.py:148-178` · `server/api/views.py:72-409` · `server/api/urls.py:10-46`

| Field | Assessment |
|---|---|
| Evidence | Nine ModelViewSets and the worker trigger explicitly use AllowAny. DRF IsAuthenticated is only the default. No role policy appears on these views. |
| Root cause | Public reading and privileged mutation share the same permission declaration. |
| Consequence | If reachable without a separate gate, shared scientific records and costly actions lack application-level authorization. External reachability untested. |
| Check | Compare per-view policy and router declarations against the intended permission matrix. No live requests. |
| Remediation and acceptance | Separate public approved read projections. Require scoped permissions for writes, execution, exports and approval. Make run products immutable. Test every role and action before exposure. |

## R07

**Run identity collisions silently corrupt historical relationships**

CRITICAL · P0 · Persistence · Reproduced · High confidence

`server/api/models.py:94,125,220` · `server/api/views.py:1543-1566,1586-1639` · `src/fusion/hotspot_detector.py:75` · `src/data/carbonmapper.py:187`

| Field | Assessment |
|---|---|
| Evidence | Second and third runs each linked zero detections, plumes and tasks but five attributions to first-run plumes. |
| Root cause | Locally enumerated IDs are globally unique, bulk conflicts ignored and parents found by first global ID. |
| Consequence | Results do not describe their own run. Comparisons and reruns can reuse stale coordinates and rates. |
| Check | worker.json, linked and foreign_run_plume. Replay identical fixtures three times. |
| Remediation and acceptance | Separate immutable source acquisitions from run associations. Enforce run-local IDs and foreign key consistency. Reconcile persisted counts and reject conflicts. |

## R08

**Unverified candidates including demo repeats reach SMS dispatch**

HIGH · P0 · Alerts · Reproduced with stub · High confidence

`server/api/views.py:564-585,1543-1583` · `server/api/sms_alerts.py:23-27,127-207`

| Field | Assessment |
|---|---|
| Evidence | Five stubbed messages per run, including repeats with zero newly linked detections. No notification was sent. |
| Root cause | Selection precedes attribution, deduplication and successful completion. Delivery is independent of mode. |
| Consequence | False alerts, duplicate cost and possible location disclosure when configured. |
| Check | worker.json sms_attempts_stub. No provider access needed. |
| Remediation and acceptance | Default deny external delivery. Use an approved event outbox with deduplication, separate demo sink, budgets and consent-aware recipients. Verify retries send once. |

## R09

**Worker loses inversion records and declares success**

HIGH · P0 · Reliability · Reproduced · High confidence

`server/api/views.py:747-780,835-849,1641-1695` · `src/fusion/spatial_join.py:14-31`

| Field | Assessment |
|---|---|
| Evidence | Storage reads attr.latitude and longitude instead of plume_lat and plume_lon. Exceptions are swallowed. A second loop computes results but never persists them. Zero rows across three completed runs. |
| Root cause | Separate storage and display loops use incompatible contracts. Completion ignores stage outcomes. |
| Consequence | Accuracy endpoint has no worker data in the fixture and run summaries conceal failure. |
| Check | worker.json, compare actual to inversions. Inspect exact attributes. |
| Remediation and acceptance | Compute once. Validate typed result and linkage, save transactionally, record stage errors, fail or mark partial when counts disagree. |

## R10

**No support for marketed detection performance or scale**

HIGH · P0 · Claims · Confirmed evidence gap · High confidence

`frontend/src/pages/Landing.jsx:93-98,251` · `models/dataset/India_Methane_Hotspots.csv:1-172` · `README.md:1-17`

| Field | Assessment |
|---|---|
| Evidence | 94%, 312+, 4.2M and 24/7 are literals. All 171 labels are 1. No reference outcomes, negative set, scheduled monitoring service or validation record supplied. |
| Root cause | Presentation metrics lack a defined estimand, denominator and run provenance. |
| Consequence | Readers can infer tested accuracy and continuous coverage without evidence. |
| Check | Inspect stats array and observations.json labels. Compare tracked inventory with claimed benchmark. |
| Remediation and acceptance | Withdraw unsupported figures until linked to dated, independently validated results including false alarms, coverage and uncertainty. |

## R11

**Live pseudo-counts are screened twice**

HIGH · P1 · Detection · Reproduced with fixture · High confidence

`src/data/sentinel5p.py:159-218,227-257` · `src/fusion/hotspot_detector.py:48-92`

| Field | Assessment |
|---|---|
| Evidence | Truncated sample above max(0, sigma−0.5) then integer clip of 30z to 10–200 then another mean and sample SD test. An 8 SD input failed in a seven-point fixture. |
| Root cause | Two statistics on different populations share count and sigma terminology. |
| Consequence | Threshold has no fixed physical or null interpretation. Extreme alerts can vanish. Clipping creates ties. |
| Check | observations.json mock_s5p with regional mean 1800 and SD 10. |
| Remediation and acceptance | Keep XCH4, quality, support and background separate. Fit a forward-only local residual model, validate once on withheld observations and measure missed events. |

## R12

**Sampling and quality support cannot be reconstructed**

HIGH · P1 · Remote sensing · Confirmed code · High confidence

`src/data/sentinel5p.py:137-181,207-219` · `server/api/gee_service.py:125-145,228-283,347-430,517-625`

| Field | Assessment |
|---|---|
| Evidence | Period means and sampled pixels with no retained observation counts, precision, quality history, per-orbit metadata or sensitivity to missing scenes. No downstream checks of upstream masking. |
| Root cause | Composite means are treated as comparable observations across heterogeneous places and times. |
| Consequence | Cloud gaps, retrieval bias, local background and averaging may hide short events or mimic sources. Actual contamination unmeasured. |
| Check | Trace selected band and fields carried into each product. No remote coverage test. |
| Remediation and acceptance | Version the upstream product and QA rules. Record coverage, uncertainty, native support and time. Compare masks, resolutions and upwind/seasonal controls. |

## R13

**CSV count and raster lineage are unresolved**

HIGH · P1 · Data · Measured discrepancy · High confidence

`models/dataset/India_Methane*` · `src/data/sentinel5p.py:310-384` · `documentations/server/pipeline/01-sentinel5p.md:25-54,123`

| Field | Assessment |
|---|---|
| Evidence | 171 rows versus 1,281 documented. No time field. Only 53 locations on positive mask cells. Count sum 1,198 versus 522 positive pixels. Maps align with each other. |
| Root cause | No versioned export recipe, temporal manifest, feature definition or relationship contract. |
| Consequence | Reproduction and claims about persistence are unsupported. Centroids or different periods could explain differences. |
| Check | observations.json and checks.json, compare point indexing and connected components. |
| Remediation and acceptance | Recover generating code, dates, QA and aggregation definitions. Version and validate correspondence or retire the bundle from evaluation. |

## R14

**Tasking is disconnected from the plume search**

HIGH · P1 · Temporal fusion · Confirmed code · High confidence

`src/fusion/tasking_simulator.py:38-77` · `src/pipeline.py:249-299` · `server/api/views.py:599-667` · `src/data/carbonmapper.py:62-88`

| Field | Assessment |
|---|---|
| Evidence | Only one simulator satellite, acquired immediately. No matching call. Live query uses full AOI and 365 days with limit 50 and no pagination. Demo samples all candidates with replacement. |
| Root cause | There is no acquisition-to-candidate identity, coverage or time constraint. |
| Consequence | Unrelated historical events can be presented as confirmation of a recent screen. Censoring and duplicates bias counts. |
| Check | Compare replay at 0.1 with 15 tasks and 22 plumes. Trace bbox and date inputs. |
| Remediation and acceptance | Maintain independent catalog and task tables. Match footprints, dates and IDs, process pagination and report coverage, unmatched and stale cases. |

## R15

**STAC defaults create false precision and biased locations**

HIGH · P1 · Parsing · Reproduced with fixtures · High confidence

`src/data/carbonmapper.py:81-91,111-154` · `src/pipeline.py:414-420`

| Field | Assessment |
|---|---|
| Evidence | Empty metadata becomes good oil_gas with zero rate and uncertainty. A valid zero latitude loses longitude. Closed square gives 20.4,70.4 instead of 20.5,70.5. Null geometry raises. Zero truth leaves error_pct unset for numeric formatting. |
| Root cause | Permissive defaults, truthiness and vertex averaging substitute for validated source geometry. One parse error can discard a page. |
| Consequence | Wrong site, false certainty, fallback simulation or broken CLI for a matched zero-rate row. |
| Check | observations.json invalid and inspect outer exception handler. Provider schema not verified. |
| Remediation and acceptance | Validate versioned units, IDs, ranges, nulls and geometry per item. Preserve unknowns and reject invalid items with reasons. Handle absent relative errors. |

## R16

**Steel name matches are treated as verified Indian source facilities**

HIGH · P1 · Inventory · Confirmed code and outputs · High confidence

`server/api/management/commands/seed_industries.py:25-70,100-138,214-252` · `reports/MSH-20260311-OSM-N11383140848.md:9-40`

| Field | Assessment |
|---|---|
| Evidence | Rectangle and unanchored brand/name matches including SAIL. Centers are used for non-nodes. Records default to active, India, other. One stored report names a park in Chattogram with unknown operator and low confidence. |
| Root cause | No boundary, plant identity, operating history or methane sector validation. |
| Consequence | Non-industrial features and neighboring jurisdictions can enter compliance drafts. Exact historical import path unverified. |
| Check | Compare local OSM reports to selection rules. Verify sample against authoritative boundaries before use. |
| Remediation and acceptance | Require polygon membership, sector and facility validation, dated provenance, unique sites and explicit unknown operator. Incorporate alternative sectors. |

## R17

**Demo facilities are generated around target signals**

HIGH · P1 · Leakage · Reproduced · High confidence

`generate_demo_industries.py:28-52,81-133` · `src/data/infrastructure.py:85-104,143-204`

| Field | Assessment |
|---|---|
| Evidence | Rebuilding 55 sites from the same hotspots yielded 5/5 matches versus 0/5 from the shipped demo CSV and 1/5 from the default fallback. Live generator can center sites on catalog plumes. |
| Root cause | The evaluation inventory depends on the signal being evaluated. The default loader chooses database or generated sites, not the bundled file. |
| Consequence | Attribution can improve by construction. Names of existing operators can be assigned randomly. |
| Check | replay.json generator_matches and observations.json sigma_2. Explicitly distinguish generated and bundled data. |
| Remediation and acceptance | Keep demo namespaces fictitious and disconnected. Freeze an independently sampled inventory before acquisitions. Test against shuffled and dense decoys. |

## R18

**Wind timing, dispersion and stability mismatch**

HIGH · P1 · Meteorology · Reproduced sensitivity · High confidence

`src/plume/wind.py:44-115` · `src/plume/gaussian_plume.py:27-33,116-148` · `src/pipeline.py:108-111,394-409` · `server/api/views.py:744-779`

| Field | Assessment |
|---|---|
| Evidence | Current 10 m forecast request ignores datetime. Synthetic fallback, speed-only class and fixed D fit. Direction is printed without a geospatial rotation. C to D mean error 23.06% vs 2.82% matched. |
| Root cause | A wind-aligned toy field is used without event-time transport or validated effective wind. |
| Consequence | Flux and source position shift under plausible model discrepancy. Historical observations cannot be reconstructed. |
| Check | replicates.py paired fields and fits.csv wind_bias. No live wind tested. |
| Remediation and acceptance | Use time- and height-matched transport, explicit coordinate rotation and source height, validated stability and ensembles. Abstain under unsupported conditions. |

## R19

**Nominal 95% intervals have no validated coverage**

HIGH · P1 · Uncertainty · Reproduced · High confidence

`src/plume/inversion.py:90-93,129-131,175,229-261`

| Field | Assessment |
|---|---|
| Evidence | CI compares raw predictions to scaled observations, uses inverse scalar curvature of MSE without noise covariance, ignores nuisance fits and falls back to ±30%. All 80 sweep intervals match that band. |
| Root cause | Training objective, error model and uncertainty computation disagree. |
| Consequence | Misleading precision. Only 12/30 covered in C to D replicates and 0/10 in the wind stress. |
| Check | fits.csv equals_30pct_band and replicates.csv covered. |
| Remediation and acceptance | Use consistent units and a justified likelihood with correlated errors, profile or ensemble nuisance parameters and validate interval coverage out of sample. Flag unavailable intervals. |

## R20

**No signal can converge to a positive rate**

HIGH · P1 · Numerical robustness · Reproduced · High confidence

`src/plume/inversion.py:82-104,126-147,175-197` · `src/fusion/hotspot_detector.py:48-80`

| Field | Assessment |
|---|---|
| Evidence | Zero field returned 35.9997 kg/h and converged. One NaN yielded non-finite fit. NaN count raises ValueError. |
| Root cause | Positive parameterization and loss stagnation lack finite, information and detection checks. |
| Consequence | False positive estimate or propagation of unusable values and job failure. |
| Check | observations.json invalid. Inputs are controlled arrays. |
| Remediation and acceptance | Validate dimensions, finite masks, sensitivity, sufficient valid samples and physical bounds. Return no-detection or invalid state. Add null tests. |

## R21

**Repeated instantaneous rates charted as monthly tonnes**

HIGH · P0 · Units and trends · Reproduced aggregate and confirmed label · High confidence

`server/api/views.py:931-942,995-1039` · `frontend/src/components/charts/Charts.jsx:52-53,94-99` · `server/api/models.py:138,165`

| Field | Assessment |
|---|---|
| Evidence | Three replays of the same 708.34 kg/h produced a chart input of 2125.02 using insertion month. Chart labels tons. |
| Root cause | Rate sums are treated as integrated mass, with processing dates replacing event time and reruns mixed. |
| Consequence | Spurious trends and incorrect inventories. |
| Check | worker.json trend and attribution_rate_sum compared to cli_no_llm.metrics, then inspect chart. |
| Remediation and acceptance | Separate rates, counts and mass. Deduplicate events, preserve acquisition time, integrate only with measured or justified duration, label missing periods. |

## R22

**Mixed proxies and mock values labeled methane concentration**

HIGH · P0 · Map integrity · Confirmed code and reproduced aggregation · High confidence

`server/api/views.py:1165-1242` · `frontend/src/pages/LiveMap.jsx:236-265,397-450,536-560` · `frontend/src/components/map/HeatmapLayer.jsx:25-34,66-69`

| Field | Assessment |
|---|---|
| Evidence | DB mixes raw and detected counts with rescaled kg/h. Fixture returned 518 points. Embedded fallback assigns mean 1847. Anomaly intensity also uses relative scores. Legend uses ppb. |
| Root cause | Shared display contract loses units, dates and origin. Screen-space smoothing is presented as a concentration field. |
| Consequence | Users can interpret database density or demo values as current atmospheric evidence. |
| Check | Trace heatmap branches and worker.json fallback_points. No browser test. |
| Remediation and acceptance | Only display ppb for verified XCH4, separate score and density layers, provide permanent provenance and missing states. Fix shared scales. |

## R23

**Annual projections assume continuous emission**

HIGH · P1 · Impact · Confirmed outputs · High confidence

`src/agent/reporting_agent.py:191-205,309-319` · `src/agent/tools.py:55-81` · `reports/MSH-20260311-DEMO-0011.md:22-40`

| Field | Assessment |
|---|---|
| Evidence | Rate multiplied by 8,760 hours then GWP20 factor 80. One DEMO report paired with catalog-labeled data states 65,801.3 tonnes CH4/year. |
| Root cause | No persistence, duty cycle, monitoring coverage or factor provenance model. |
| Consequence | A single event may be extrapolated by orders of magnitude. Scenario and inventory are indistinguishable. |
| Check | Compare annual and rate fields and source labels in local files. |
| Remediation and acceptance | Report a conditional scenario and duration range only. Record factor version, horizon and source type. Estimate occurrence with repeated independent observations. |

## R24

**Same-day reports overwrite and lose evidence links**

HIGH · P1 · Report history · Reproduced · High confidence

`src/agent/reporting_agent.py:144-148` · `src/pipeline.py:455-463` · `server/api/views.py:1698-1747`

| Field | Assessment |
|---|---|
| Evidence | Each worker run claimed three reports, only two persisted, ultimately linked 0,0,2. Attribution always null. Confidence inferred from risk. |
| Root cause | ID is day plus facility and upsert replaces prior history. Risk is mistaken for evidential confidence. |
| Consequence | Historical accountability lost. High rates can appear highly certain regardless of distance. |
| Check | worker.json reports_still_linked and inspect defaults in _store_reports. |
| Remediation and acceptance | Version reports by event, run, evidence and revision. Save attribution and distinct uncertainty, severity and review fields. Count committed records. |

## R25

**Raw identity and severity differ across entry points**

HIGH · P1 · Data integrity · Reproduced · High confidence

`server/api/management/commands/seed_data.py:55-109` · `server/api/views.py:1523-1566,1586-1601` · `src/data/sentinel5p.py:316-345`

| Field | Assessment |
|---|---|
| Evidence | Seed uses system:index and fixed 10/50 cutoffs. Worker looks for system_index then row number. 171 rows became 342, with 56 class disagreements. Detection and task parent fields left blank. |
| Root cause | Duplicate loaders use incompatible keys and classifiers. |
| Consequence | Spatial duplicates and stale rows contaminate the map. Reruns cannot be reconciled with source samples. |
| Check | worker.json after_seed and raw_after_runs, observations.json seed_severity_disagrees. |
| Remediation and acceptance | Use one source ID and versioned classification, link acquisition, detection and task. Require idempotent seed and replay tests. |

## R26

**Alerts and case states do not reflect evidence**

HIGH · P1 · UI semantics · Confirmed code · High confidence

`frontend/src/pages/Alerts.jsx:36-55` · `frontend/src/components/layout/DashboardLayout.jsx:40-53` · `frontend/src/pages/SuperEmitters.jsx:155-171,575-635` · `server/api/views.py:908-915,945-961`

| Field | Assessment |
|---|---|
| Evidence | Client expects Critical/High while backend severity is Severe/Moderate/Low. All scored rows count as detected. Priority becomes Active/Investigating/Resolved. Chosen-period markers can overlay a seven-day tile. |
| Root cause | Severity, task priority, lifecycle, time and event detection are conflated. |
| Consequence | Missed urgent alerts, false resolution or temporal association. Dashboard count can be 171 for five flags. |
| Check | Compare worker linked counts with schema and UI mappings. No actual case transition exists. |
| Remediation and acceptance | Define versioned semantics, filter flags, use reviewed transitions and time-consistent layers. Test all categories and missing values. |

## R27

**Disabled LLM still invokes enrichment paths**

HIGH · P0 · Privacy and control · Reproduced with stubs · High confidence

`src/pipeline.py:104-119,438-453,514-523` · `src/agent/reporting_agent.py:162-207` · `src/agent/gemini_service.py:111-182,221-252` · `server/api/views.py:816-842`

| Field | Assessment |
|---|---|
| Evidence | CLI use_llm false reached three owner queries and three LLM initialization calls in the worker fixture. Query templates include location and identity. API passes only Ollama model and URL when enabled. |
| Root cause | Flag controls CLI text instead of enforcing provider isolation. Orchestrators configure providers differently. |
| Consequence | Potential unintended third-party disclosure and non-reproducible output. No actual transmission established. |
| Check | worker.json cli_no_llm. Inspect provider constructors, do not contact services. |
| Remediation and acceptance | Enforce a single provider policy before constructing clients. Separate search consent. Offline tests must assert zero provider calls. |

## R28

**Untrusted narratives lack evidence validation**

HIGH · P1 · LLM integrity · Conditional risk · Medium confidence

`src/agent/gemini_service.py:196-260,273-330` · `src/agent/reporting_agent.py:240-270,281-336,386-401` · `src/agent/prompts.py:1-27,85-101`

| Field | Assessment |
|---|---|
| Evidence | Web snippets and facility metadata enter prompts, generated text and links enter reports. Search sources may be listed without per-claim verification. No eval corpus or output schema. |
| Root cause | Free text is reused as evidence and recommendations without independent grounding checks. |
| Consequence | Misidentified owners, unsupported legal assertions or misleading output. No adversarial behavior proved. |
| Check | Review evidence path and section heuristics only. |
| Remediation and acceptance | Use source IDs and validated structured facts. Treat retrieved text as untrusted, minimize fields, force abstention when unsupported and require human approval with reviewer logs. |

## R29

**Client and server token contracts differ**

HIGH · P1 · Authentication · Confirmed contract · High confidence

`frontend/src/services/api.js:17-35,274-289` · `frontend/src/components/auth/ProtectedRoute.jsx` · `server/server/settings.py:160-169` · `server/api/views.py:1752-1820`

| Field | Assessment |
|---|---|
| Evidence | Client sends Bearer, DRF reports keyword Token. Route checks stored presence. Tokens reused on login. Local logout has no matching revocation API. |
| Root cause | Navigation, credential lifetime and server authentication are separate untested mechanisms. |
| Consequence | Requests may be treated as anonymous, policy tightening can break the UI and sessions may outlive logout. |
| Check | worker.json token_scheme compared with api.js. No real credentials used. |
| Remediation and acceptance | Align one supported scheme, expiration and revocation. Choose protected storage and CSRF controls appropriate to it. Verify login, logout and permission transitions. |

## R30

**In-process jobs are not durable or cost bounded**

HIGH · P1 · Operations · Confirmed design, conditional impact · High confidence

`server/api/views.py:375-409,456-487,809-877` · `server/api/gee_service.py:24-57,99-121` · `src/data/sentinel5p.py:67-127`

| Field | Assessment |
|---|---|
| Evidence | Daemon thread per job. One executor per timed operation can outlive caller. Interactive authentication on failure. Retry global reset bypassed on early return. No durable lease or checkpoint. |
| Root cause | Process lifetime and request throttles stand in for workflow ownership and capacity limits. |
| Consequence | Orphaned running jobs, lost partial work, provider quota costs and contention under concurrency. |
| Check | Review shutdown, return and failure paths. No load testing. |
| Remediation and acceptance | Bound workers, queues and provider concurrency. Use idempotent job keys, time budgets, heartbeats, reconciliation, noninteractive credentials and scoped retry settings. |

## R31

**Migration drift and unsafe inventory replacement**

HIGH · P1 · Schema and recovery · Dry-run confirmed, loss conditional · High confidence

`server/api/migrations/0001_initial.py:105,124` · `server/api/models.py:105-108,175-182,157-158,252-256` · `server/api/management/commands/seed_industries.py:153-175,255-272`

| Field | Assessment |
|---|---|
| Evidence | Dry run proposed two alterations including required CASCADE to nullable SET_NULL. Optional clear deletes facilities before the remote fetch and related rows use cascades. |
| Root cause | Models and migration history diverge. Replacement lacks staging and atomic promotion. |
| Consequence | Failed refresh or deletion can remove evidence or meet incompatible constraints. |
| Check | worker.json migration_plan. Inspect ordering only. No deletion exercised. |
| Remediation and acceptance | Review and migrate schema on a restored copy. Stage and validate imports before atomic activation. Retain immutable site versions. Prove restore and rollback. |

## R32

**No executable project regression coverage found**

HIGH · P1 · Testing · Reproduced · High confidence

`server/api/tests.py:1-3` · `test_carbonmapper.py:17-99,145-166` · `frontend/package.json:6-10`

| Field | Assessment |
|---|---|
| Evidence | Django ran zero tests. Root file executes network smoke code on import and exits 1 without credentials. Frontend has no test script. |
| Root cause | Manual connectivity and demonstrations substitute for offline assertion tests. |
| Consequence | A green build or empty suite misses major numerical and run-integrity failures. |
| Check | worker.py and replay.py with network blocked. Do not collect the smoke file in a credentialed context. |
| Remediation and acceptance | Move live checks behind explicit opt-in. Add unit, contract, numerical and persistence fixtures, migration checks and independent science gates in CI. |

## R33

**Diagnostics include sensitive details**

HIGH · P1 · Privacy and diagnostics · Confirmed code, disclosure conditional · High confidence

`test_carbonmapper.py:49-52` · `server/api/sms_alerts.py:87-122` · `server/api/views.py:869-874,1264-1269,1313-1322` · `server/api/serializers.py:139-153`

| Field | Assessment |
|---|---|
| Evidence | Smoke script prints token fragments. SMS logging records delivery identifiers. Raw exception text and tracebacks can reach API objects. |
| Root cause | No common redaction or separation of internal diagnostics and public state. |
| Consequence | Credentials, recipients, filenames or provider details could appear outside their intended context. No leak confirmed. |
| Check | Inspect logging and serialization declarations only. |
| Remediation and acceptance | Remove token fragments and personal identifiers. Return sanitized codes and correlation IDs. Restrict diagnostic access, review retained logs and rotate any credentials confirmed exposed. |

## R34

**Partial result pages and inconsistent radius selection**

MEDIUM · P1 · API contract · Confirmed contract · High confidence

`frontend/src/services/api.js:41-45,63-81` · `frontend/src/pages/LiveMap.jsx:410,599` · `server/api/views.py:117-156` · `server/server/settings.py:149-152`

| Field | Assessment |
|---|---|
| Evidence | Client discards next and count. DRF default 50 with no page_size query parameter. Nearby sends radius, server reads radius_km with default 10. Main facility GeoJSON bypasses pagination. |
| Root cause | Service functions imply complete collections without negotiating server limits. |
| Consequence | Reports, alerts and map fallback can omit later rows. Nearby distance can differ from request if helper used. |
| Check | worker.json page_size_param and service comparisons. |
| Remediation and acceptance | Return typed pages and totals, explicitly traverse or paginate. Validate units and test 51+ records and nondefault radii. |

## R35

**Inconsistent numeric, date and bounds validation**

MEDIUM · P1 · Input contracts · Confirmed code · High confidence

`server/api/views.py:1250-1296,1352-1375,1420-1483` · `server/api/serializers.py:21-78` · `src/config.py:57-85`

| Field | Assessment |
|---|---|
| Evidence | Some int conversions precede guarded blocks. Date parsing checks format without common window rules. Coordinate decimals do not impose geographic extents. Environmental parameters parsed at import. |
| Root cause | Validation spread across UI, views, dataclasses and ORM. |
| Consequence | Invalid ranges or unsupported inputs can fail requests, degrade quality or waste resources. No service stress attempted. |
| Check | Review parser and serializer contracts against geographic and sampling domains. |
| Remediation and acceptance | Centralize typed validation of finiteness, spatial bounds, ordered dates, window limits, scale, counts and units. Check errors are structured and safe. |

## R36

**Missing values not represented by loader sentinel**

MEDIUM · P1 · Raster quality · Reproduced · High confidence

`src/data/sentinel5p.py:362-384` · `models/dataset/India_Methane_Map.tif`

| Field | Assessment |
|---|---|
| Evidence | 64,429 NaNs, all 95,580 cells mask-valid and no nodata metadata. Loader substitutes −9999 without transforming the array. |
| Root cause | Metadata assumption replaces inspection of finite data. |
| Consequence | Consumers relying on sentinel equality retain NaNs. Current pipeline uses CSV or GEE, limiting direct impact. |
| Check | Compare checks.json grid and observations.json rasters to load_ch4_raster. |
| Remediation and acceptance | Combine finite and validity masks, document support and coverage and test projected and missing-data grids. |

## R37

**Short optimization budgets can raise an unbound variable**

MEDIUM · P2 · Solver · Reproduced · High confidence

`src/plume/inversion.py:124-172`

| Field | Assessment |
|---|---|
| Evidence | max_iterations=10 leaves zero LBFGS iterations and uses j after the empty loop. |
| Root cause | Loop index doubles as the iteration counter. |
| Consequence | Tuning and fast tests can crash. Default 5000 has a nonempty refinement budget when needed. |
| Check | observations.json invalid.short_fit. |
| Remediation and acceptance | Validate budgets and use explicit counters. Test zero, short, 3000 and 3001 steps, plus early stop and final objective recalculation. |

## R38

**Zero-rate records can break formatted output**

MEDIUM · P1 · Reliability · Confirmed code · High confidence

`src/plume/inversion.py:180-185` · `src/pipeline.py:412-420` · `server/api/models.py:198-203`

| Field | Assessment |
|---|---|
| Evidence | The solver exposes error_pct=None for nonpositive or absent truth. CLI compares the optional value with a number. ORM repr formats it as a float. |
| Root cause | Missing relative error has no display contract. |
| Consequence | A valid no-estimate case may terminate the CLI or admin rendering. |
| Check | Compare parser defaults with error computation and format specifiers. |
| Remediation and acceptance | Distinguish zero and missing rates, report absolute error or unavailable, and test null rendering across all surfaces. |

## R39

**Clean installation and environments are not specified consistently**

HIGH · P1 · Deployment · Confirmed configuration · High confidence

`server/README.md:36-59,312-322` · `server/server/settings.py:18-34,85-105,182-200` · `src/config.py:11-14,56-87` · `frontend/vite.config.js:6-10` · `src/pipeline.py:512-523`

| Field | Assessment |
|---|---|
| Evidence | Root .env documented, separate server and src paths loaded. Secret and DB settings need provisioning. Default allowed frontend port 5173 versus Vite 3000. CLI always passes its own mode. Worker GEE and service project selection differ. |
| Root cause | No tested single deployment manifest or startup checks. |
| Consequence | Clean boot, browser access and matching data source selection depend on local state. Local overrides may mitigate. |
| Check | Compare defaults without loading private files. Inspect inventory and deployment steps. |
| Remediation and acceptance | Define typed environment schema, safe example, explicit mode precedence, provider identity, TLS and reverse proxy contract, database readiness and clean-install CI. |

## R40

**Python and model environments lack a reproducible lock**

MEDIUM · P1 · Supply chain · Confirmed gap · High confidence

`requirements.txt:1-30` · `frontend/package-lock.json` · `src/agent/reporting_agent.py:50-72` · `server/README.md:320-322`

| Field | Assessment |
|---|---|
| Evidence | 23 lower bounds, no Python lock, model digest or deploy server requirement for the documented Gunicorn command. Raster CRS lookup needed matching PROJ_DATA. Node lock has integrity metadata. |
| Root cause | Build and runtime context are assumed rather than captured. |
| Consequence | Drift between machines and difficulty triaging fixes or reproducing reports. Specific vulnerable versions unverified. |
| Check | inventory.py, environment.json and deployment notes. No advisory service used. |
| Remediation and acceptance | Lock tested artifacts by platform with hashes, split optional stacks, pin model lineage, verify native libraries, scan via approved advisory snapshots and rebuild cleanly. |

## R41

**Global materialization and nested lookups scale with history**

MEDIUM · P2 · Scalability · Confirmed design, capacity untested · High confidence

`src/data/infrastructure.py:124-137,226-235` · `src/fusion/spatial_join.py:56-69` · `server/api/views.py:352-372,1044-1239,1624-1639` · `frontend/src/services/api.js:176-194`

| Field | Assessment |
|---|---|
| Evidence | P×F scalar Haversine loop, whole-table maps and fallback, per-match ORM queries, nested run detail polled every three seconds. |
| Root cause | No bounded area projection, spatial indexing strategy or lightweight progress representation. |
| Consequence | Latency, CPU, memory and repeated reads grow with run size. Absolute limits unmeasured. |
| Check | Inspect loops, querysets and detail serializers. No load exercise. |
| Remediation and acceptance | Spatially prefilter then verify distances, batch lookups and writes, serve viewport data and a compact progress endpoint. Benchmark resource ceilings. |

## R42

**Independent orchestration and scoring paths drift**

MEDIUM · P2 · Maintainability · Confirmed code · High confidence

`src/pipeline.py:96-473` · `server/api/views.py:456-877` · `server/api/gee_service.py:304-662` · `src/data/infrastructure.py:106-139`

| Field | Assessment |
|---|---|
| Evidence | CLI and API repeat seven stages with different receptor counts, noise, reporting and errors. Library bootstraps Django. Two map analyses repeat a different z rule. |
| Root cause | Transport, simulation, storage and presentation share responsibility with implicit global setup. |
| Consequence | Fixes applied in one path may not reach another and evaluations are not comparable. |
| Check | Diff stage contracts including replay.json and worker.json. |
| Remediation and acceptance | Move shared stages to one typed run service with injected adapters. Preserve clearly named separate exploratory products. Require parity tests. |

## R43

**Notebook and benchmark documentation describe a different run**

MEDIUM · P2 · Reproducibility · Reproduced · High confidence

`demo_pipeline.ipynb:174-179` · `server/README.md:218-246` · `documentations/server/pipeline/00-overview.md:103-115` · `src/plume/inversion.py:42-54`

| Field | Assessment |
|---|---|
| Evidence | Notebook cell 12 fails on absent Featherless config. Docs describe 0.1 learning rate, 300 warm-up, 200 API receptors. Code uses 0.05, 500 and 500 respectively. No saved benchmark manifest. |
| Root cause | Examples and claims evolve separately from tested implementations. |
| Consequence | A reader cannot replicate historical score changes or run every example. |
| Check | replay.json and compare settings with docs. No provider calls. |
| Remediation and acceptance | Build docs and execute notebooks from versioned offline fixtures. Use plume ID lookup, not first element. Archive exact inputs, versions, split and metrics. |

## R44

**Top-emitter order and denominators are inconsistent**

MEDIUM · P2 · Statistics · Confirmed code and threshold test · High confidence

`server/api/views.py:928-964` · `frontend/src/pages/Dashboard.jsx:126-136,336-380` · `src/fusion/hotspot_detector.py:63-82`

| Field | Assessment |
|---|---|
| Evidence | Top ten sums reloaded via id__in with default facility ordering, then five selected. At 4 sigma a critical row did not qualify. Zero-count API responses omit normal fields. |
| Root cause | Ranking and filtering contracts are not preserved through aggregation and presentation. |
| Consequence | Displayed top sites may be out of order and summary totals differ from actionable populations. |
| Check | thresholds.csv critical_unflagged and inspect queryset ordering and empty paths in views.py:171-178,247-258,292-302. |
| Remediation and acceptance | Keep annotated ordering, emit consistent empty schemas, label populations and explicitly define whether priority is conditional on selection. |

## R45

**Unreferenced helpers and tracked generated metadata complicate maintenance**

LOW · P3 · Hygiene · Confirmed source scope · High confidence

`frontend/.vite/deps/_metadata.json` · `frontend/src/hooks/useApi.js:10-42` · `src/fusion/tasking_simulator.py:77-108` · `server/api/sms_alerts.py:211-end` · `src/data/infrastructure.py:143-162,226-235`

| Field | Assessment |
|---|---|
| Evidence | No application callers found for several helpers. find_nearest annotation describes facilities rather than tuples. Advertised GeoJSON falls through to synthetic. Cache files tracked. |
| Root cause | Public contracts, experimental helpers and build outputs are mixed. |
| Consequence | New integrations may trust an unsupported input format or stale examples. Current loader is invoked without an explicit data path. |
| Check | Inspect inventory and references. Compare file suffix branches and return values. |
| Remediation and acceptance | Remove tracked caches, explicitly reject unsupported formats and test supported helper signatures. Promote any independently used helpers to documented APIs. |

## R46

**Basic coordinate and forward-equation checks pass**

INFORMATIONAL · P3 · Numerical controls · Reproduced · High confidence

`src/data/infrastructure.py:237-249` · `src/plume/gaussian_plume.py:96-151` · `server/api/views.py:1044-1139`

| Field | Assessment |
|---|---|
| Evidence | One equatorial degree gives 111.195 km. Centerline analytic value, crosswind symmetry, far-upwind suppression and inverse wind checks pass. GeoJSON order is longitude then latitude. |
| Root cause | These limited invariants are consistent with the stated local equations. |
| Consequence | Useful regression anchors. They supply no validation of satellite retrieval or source attribution. |
| Check | checks.py forward_test and distance_1deg_at_equator. |
| Remediation and acceptance | Retain invariants and extend to projection changes, geolocation error and independently measured fields. |
