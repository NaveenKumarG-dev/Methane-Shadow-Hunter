# Remediation work packages

[Phased plan](REMEDIATION-PLAN.md) · [Filterable tracker](remediation-tracker.csv) · [Original register](issue-register.md)

**Planning status — all 46 entries are open.** These are proposed changes and future tests. No work package has been implemented or accepted. The original finding and source references are linked from each heading. Use the [first-phase checklist](REMEDIATION-PLAN.md#containment) before any permanent work.

The sequence below is dependency-safe for engineering work. A dependency means that the specified contract or control must be available and tested. It does not grant operational use. Formal scientific and release decisions also require the [validation gates](REMEDIATION-PLAN.md#validation). A disabled feature is contained and remains unvalidated until its evidence is accepted. Roles indicate suggested leads, not assigned individuals.

## Phase 1 · Contain critical risks

### R27

**[Disabled LLM still invokes enrichment paths](issue-register.md#r27)**

HIGH · P0 · Platform lead · Phase 1 containment required

No prior work package is required.

Resolve mode, model, search, notifications and persistence capabilities once before client creation. Pass policy into both entry points. Keep all external effects disabled for a disconnected demo.

| Decision input | Requirement |
|---|---|
| Validation | Run CLI and worker with enrichment above threshold, missing flags, conflicting settings, an unavailable model and a forbidden provider. Count construction and calls separately. |
| Acceptance | No disabled client is instantiated or called. No automatic provider substitution occurs. Both entry points record identical redacted policy for equivalent inputs. |
| Retain | Capability matrix and call counts |

### R10

**[No support for marketed detection performance or scale](issue-register.md#r10)**

HIGH · P0 · Product lead · Phase 1 containment required

No prior work package is required.

Remove unsupported numbers from public surfaces. Add a claim inventory linking any future figure to metric definition, sample, period, uncertainty, underlying run and approving reviewer.

| Decision input | Requirement |
|---|---|
| Validation | Search source and built output, render landing and reporting surfaces, and exercise expired or missing evidence links. |
| Acceptance | Zero unsupported active claims. An evidence-free, expired or out-of-scope figure cannot render. Historical examples are conspicuously archived and excluded from current totals. |
| Retain | Claim inventory and rendered snapshots |

## Phase 2 · Establish access, testing and recovery

### R32

**[No executable project regression coverage found](issue-register.md#r32)**

HIGH · P1 · QA lead

No prior work package is required.

Create isolated unit, contract, integration and scientific test groups. Move the live smoke script behind explicit opt-in. Convert audit cases to tests of corrected behavior without changing the audit snapshots.

| Decision input | Requirement |
|---|---|
| Validation | Collect without secrets or network. Inject an empty suite and a known failing assertion. Exercise a disposable MySQL job separately from fast SQLite checks. |
| Acceptance | Mandatory suites collect tests and fail on missing tests or regressions. No external call during discovery. Each subsequent item adds a named passing regression test before closure. |
| Retain | CI discovery log, failure-control run and test index |

### R39

**[Clean installation and environments are not specified consistently](issue-register.md#r39)**

HIGH · P1 · Platform lead

Requires [R32](#r32).

Define one validated settings schema, mode precedence and redacted examples. Configure database, service identity, origins, worker, TLS and static assets consistently. Remove interactive authentication from service startup.

| Decision input | Requirement |
|---|---|
| Validation | Boot from a clean shell with each supported profile. Test missing settings, conflicting modes, allowed UI origin, disallowed origin, proxy HTTPS and database readiness. |
| Acceptance | Documented setup boots UI, API and worker on supported hosts. Invalid operational configurations fail before work starts. No implicit project selection, authentication prompt or secret in example files. |
| Retain | Boot transcript and configuration matrix |

### R40

**[Python and model environments lack a reproducible lock](issue-register.md#r40)**

MEDIUM · P1 · Platform lead

Requires [R39](#r39).

Lock native and Python packages by platform and separate optional stacks. Enforce JS lock integrity. Record model versions or immutable identifiers where available and document provider drift limitations.

| Decision input | Requirement |
|---|---|
| Validation | Build twice from clean environments, validate dependencies, identify raster CRS, run CPU smoke tests, compare manifests, and scan an approved dated advisory snapshot. |
| Acceptance | Same supported inputs resolve the same artifacts. No unresolved dependency conflicts in the application environment. Native data matches binaries. No unreviewed blocking advisory or unversioned model used for a reproducibility claim. |
| Retain | Lock digests, component inventory, advisory disposition and clean-build logs |

### R33

**[Diagnostics include sensitive details](issue-register.md#r33)**

HIGH · P1 · Security lead

Requires [R32](#r32).

Introduce safe error codes and correlation IDs. Remove credential fragments, recipient details and provider payloads from shared logs, serializers and run errors. Define access, retention and incident review.

| Decision input | Requirement |
|---|---|
| Validation | Use invented canary values in stub failures for auth, catalog, SMS and model paths. Inspect console, logs, stored outcomes, UI, API and test artifacts. |
| Acceptance | No canary, traceback or raw provider body reaches an unauthorized surface. Restricted diagnostics correlate to a request. Review any historical exposure separately and document required rotation or notification decisions. |
| Retain | Redaction test results and historical review record |

### R29

**[Client and server token contracts differ](issue-register.md#r29)**

HIGH · P1 · Security lead

Requires [R39](#r39), [R33](#r33).

Adopt a single documented browser authentication contract. Prefer a same-origin Django session with protected cookies and CSRF for this first-party UI. Document any separate machine credentials, expiry and revocation.

| Decision input | Requirement |
|---|---|
| Validation | Test signup, login, protected navigation, page reload, expiry, logout across tabs, CSRF behavior, and attempts to reuse a revoked test session. |
| Acceptance | The server recognizes the same principal the UI displays. Invalid, expired and revoked credentials fail. No persistent browser token is needed for the proposed session design. Unsafe session operations require valid CSRF protection. |
| Retain | Browser and server authentication contract results |

### R06

**[Declared authentication policy is overridden for mutable resources and computation](issue-register.md#r06)**

CRITICAL · P0 · Security lead · Phase 1 containment required

Requires [R29](#r29).

Separate approved read models from operations. Define server-enforced action, object and scope permissions for resource sets, custom actions, trigger, exports, GEE, admin and new approval routes. Protect historical products from generic edits.

| Decision input | Requirement |
|---|---|
| Validation | Generate the route inventory and test anonymous, viewer, operator, reviewer, admin and service identities against allowed and forbidden actions and cross-scope objects. |
| Acceptance | Every exposed action has an explicit policy and test. Default denial covers new routes. Forbidden requests have zero effects. No self-approval, mutable run product or restricted field in public output. Recheck every later route. |
| Retain | Signed permission matrix and policy test results |

### R31

**[Migration drift and unsafe inventory replacement](issue-register.md#r31)**

HIGH · P1 · Data engineering lead

Requires [R39](#r39), [R40](#r40).

Reconcile model and migration intent for priority and the inversion relationship. Establish immutable inventory revisions, staged imports, protected references, snapshot restore and atomic promotion before historical migration.

| Decision input | Requirement |
|---|---|
| Validation | Run migrations on an empty MySQL database and a restored representative copy. Interrupt acquisition and import before promotion. Restore the snapshot and reconcile keys and counts. |
| Acceptance | No pending schema drift or unexpected cascade. Failed refresh leaves the current inventory readable. A rehearsed restore meets the declared recovery objectives with matching record digests. |
| Retain | Migration diff, restore timing and reconciliation report |

### R35

**[Inconsistent numeric, date and bounds validation](issue-register.md#r35)**

MEDIUM · P1 · API lead

Requires [R32](#r32).

Define shared schemas for coordinates, units, finite values, time zones and ordering, AOI bounds, sampling scale, radius, window and size budgets. Validate settings, API inputs, files and library calls at the appropriate boundary.

| Decision input | Requirement |
|---|---|
| Validation | Exercise boundary values including zero coordinates, inverted dates, malformed numbers, NaNs, excessive extents and valid non-default options. |
| Acceptance | All invalid fixtures return documented validation outcomes before provider calls or writes. Valid normalized values round-trip with units. No unhandled server errors. |
| Retain | Schema version and positive and negative contract suite |

### R42

**[Independent orchestration and scoring paths drift](issue-register.md#r42)**

MEDIUM · P2 · Platform lead

Requires [R27](#r27), [R32](#r32), [R35](#r35).

Extract one run service with stage contracts and injected clock, random generator, providers, repository and reporter. CLI, notebook and Django become adapters. Give exploratory map analysis a separate product identity.

| Decision input | Requirement |
|---|---|
| Validation | Execute an identical fixture through CLI and worker with the same seed, policy and settings. Compare canonical intermediate and final records and errors excluding execution metadata. |
| Acceptance | One stage implementation owns every shared calculation. Equivalent runs agree within declared numerical tolerances. Importing the core requires no Django startup. No map score is silently reused as an operational detection. |
| Retain | Stage interface specification and parity diff |

### R46

**[Basic coordinate and forward-equation checks pass](issue-register.md#r46)**

INFORMATIONAL · P3 · Physics lead

Requires [R32](#r32), [R40](#r40).

Preserve the passing Haversine and Gaussian checks as reference tests. Add axis-order, projected-coordinate, known-offset and spatial-uncertainty cases. Keep external measurement validation distinct.

| Decision input | Requirement |
|---|---|
| Validation | Check equatorial one-degree distance, reflected centerline, crosswind symmetry, far-upwind suppression, doubled wind, CRS round-trip and a surveyed or independently defined coordinate fixture. |
| Acceptance | Reference distance is 111.195 ± 0.001 km and the existing centerline is 2.20282 × 10⁻⁷ kg/m³ within relative tolerance 0.00001. Symmetry and wind tests pass. Coordinate residuals stay inside the fixture error budget. |
| Retain | Numerical control report and retained reference values |

## Phase 3 · Repair evidence and run history

### R07

**[Run identity collisions silently corrupt historical relationships](issue-register.md#r07)**

CRITICAL · P0 · Data engineering lead · Phase 1 containment required

Requires [R31](#r31), [R42](#r42).

Separate immutable acquisition keys from run membership. Scope stage keys by run and version. Add constraints for valid parents and idempotency, transactional writes and explicit conflict outcomes. Reconcile old rows without guessing lineage.

| Decision input | Requirement |
|---|---|
| Validation | Repeat the audit three-run scenario, then retry concurrently with duplicate and distinct request keys. Include changed coordinates under recurring local IDs and check all parent references. |
| Acceptance | Same request key produces one logical run. Distinct requests retain independent memberships even when sharing an acquisition. Zero foreign run-specific parents, unexplained conflicts or lost prior records. Every legacy row has a disposition. |
| Retain | Per-run relationship checks and signed migration ledger |

### R03

**[Live fallback creates apparently observed plumes](issue-register.md#r03)**

CRITICAL · P0 · Data engineering lead · Phase 1 containment required

Requires [R07](#r07), [R27](#r27).

Store actual source kind and provider revision per input, including fallback reason, observed time, quality and transformation history. Propagate simulation ancestry. Separate demo storage and enforce eligibility at every sink.

| Decision input | Requirement |
|---|---|
| Validation | Return empty, rejected, unavailable and failed fixtures for GEE, STAC, inventory and wind. Combine a real-looking observation with one simulated ancestor. Replay the five-plume live fallback. |
| Acceptance | No live substitute is silently created. Each unavailable outcome is distinguished. No simulation, mixed or unverifiable record enters observed views, approved reports or delivery. The former five false observed flags become zero. |
| Retain | Provenance graph and negative sink tests |

### R25

**[Raw identity and severity differ across entry points](issue-register.md#r25)**

HIGH · P1 · Data engineering lead

Requires [R03](#r03).

Use one importer for seeds, CLI and worker. Preserve provider identifiers and granule context, define a stable fallback only for traceable inputs, version classification rules and populate parents.

| Decision input | Requirement |
|---|---|
| Validation | Seed the 171-row fixture and reingest it in shuffled order. Compare classifications under one policy and inspect links to every generated detection and task. |
| Acceptance | Exactly 171 unique fixture observations remain. Zero unexplained severity disagreements. All required parents resolve, and changing classifier version preserves previous classifications. |
| Retain | Import reconciliation and classification comparison |

### R09

**[Worker loses inversion records and declares success](issue-register.md#r09)**

HIGH · P0 · Platform lead · Phase 1 containment required

Requires [R07](#r07), [R42](#r42).

Replace dual compute and save loops with one typed calculation record referencing the correct plume coordinates and attribution. Commit the record and stage outcome together. Distinguish absent, failed, skipped and nonconverged.

| Decision input | Requirement |
|---|---|
| Validation | Run five eligible simulated fits, then introduce a storage failure, a missing parent and one nonconvergence. Verify the number of computations and persisted decisions. |
| Acceptance | Five expected fits give five stored decisions with correct links and one computation each on a successful pass. Missing required artifacts never result in success. Recovery cannot create duplicate outputs. |
| Retain | Stage ledger, failure injection results and solver call counts |

### R01

**[Worker substitutes presentation numbers for results](issue-register.md#r01)**

CRITICAL · P0 · QA lead · Phase 1 containment required

Requires [R09](#r09).

Use the persisted solver result as the sole source for per-fit estimates, status, errors and intervals. Compute aggregates over explicitly eligible records with a published denominator and rounding policy.

| Decision input | Requirement |
|---|---|
| Validation | Replay the captured five-fit fixture including the 228.0794 kg/h estimate. Test varying random seeds, null truth, failed and nonconverged results. Compare worker, CLI, API, UI and exports. |
| Acceptance | The fixed fixture returns mean APE 19.902% before display rounding. Every exposed value derives from committed inputs. No synthetic display draw or forced convergence. Invalid or absent estimates remain visibly unavailable. |
| Retain | Cross-surface snapshots and independently recomputed aggregates |

### R24

**[Same-day reports overwrite and lose evidence links](issue-register.md#r24)**

HIGH · P1 · Data engineering lead

Requires [R07](#r07), [R03](#r03).

Version reports by event, run, evidence revision and report revision. Preserve the attribution or explicit unknown status, separate risk from evidence confidence, and give files opaque immutable IDs.

| Decision input | Requirement |
|---|---|
| Validation | Create three drafts including two for one facility on the same day, retry the batch, then generate a new revision in another run. Check links and totals. |
| Acceptance | Three intended distinct drafts persist once each. Revisions preserve prior bytes, links and reviewer state. Totals equal committed records. Higher rate cannot automatically raise attribution confidence. |
| Retain | Report history fixture and artifact digests |

### R30

**[In-process jobs are not durable or cost bounded](issue-register.md#r30)**

HIGH · P1 · Platform lead

Requires [R06](#r06), [R07](#r07), [R09](#r09), [R33](#r33).

Move execution from daemon threads to durable jobs with leases, heartbeats, stage checkpoints, retry limits, provider budgets, cancellation and a recovery path. Isolate retry state by call.

| Decision input | Requirement |
|---|---|
| Validation | Restart during acquisition, persistence and finalization. Submit duplicate work, force timeouts, saturate a bounded test queue and cancel a job. |
| Acceptance | Each job reaches a reconciled terminal state or valid active lease within the agreed deadlines. Recovery is idempotent. Measured concurrency, attempts and cost stay inside declared caps. No abandoned running state or duplicated side effect. |
| Retain | Worker restart trace and resource budget report |

## Phase 4 · Qualify observations and inventories

### R13

**[CSV count and raster lineage are unresolved](issue-register.md#r13)**

HIGH · P1 · Remote sensing lead

Requires [R03](#r03), [R25](#r25).

Recover the CSV and raster export recipe, dates, units, count definition, QA and feature-to-cell relationship. If unavailable, formally restrict the bundle to named demonstration fixtures.

| Decision input | Requirement |
|---|---|
| Validation | Attempt a manifest-based regeneration. Reconcile 171 points, 522 positive cells, 53 point intersections, one missing continuous value and the historical 1,281-row claim. |
| Acceptance | Every evaluation input has reproducible provenance and documented alignment tolerance. Unrecoverable assets are excluded from benchmarking and operational use by a tested rule. No forced alignment or relabeling. |
| Retain | Dataset manifest, discrepancy log and eligibility decision |

### R36

**[Missing values not represented by loader sentinel](issue-register.md#r36)**

MEDIUM · P1 · Remote sensing lead

Requires [R35](#r35), [R46](#r46).

Combine dataset masks, declared nodata and finite checks. Preserve valid-area support and CRS. Use categorical resampling for masks and documented support-aware methods for continuous products.

| Decision input | Requirement |
|---|---|
| Validation | Read both bundled grids and projected test grids with NaN, infinity, numeric nodata, legitimate zero and partial coverage. Compare native and resampled support. |
| Acceptance | Continuous fixture has 31,151 finite cells and 64,429 excluded NaNs. No invalid value contributes to statistics. Binary zero and unknown coverage remain distinguishable. CRS and masking tests pass. |
| Retain | Raster quality report and round-trip fixtures |

### R12

**[Sampling and quality support cannot be reconstructed](issue-register.md#r12)**

HIGH · P1 · Remote sensing lead

Requires [R03](#r03), [R13](#r13), [R36](#r36).

Record granules, native support, observation opportunity, retrieval QA, valid counts, precision, per-pass UTC time, footprint, product revision and mask policy. Preserve unavailable and rejected opportunities.

| Decision input | Requirement |
|---|---|
| Validation | Use fixed scenes with variable masks, partial coverage, cloud gaps, overlapping orbits, repeated dates and no coverage. Recompute composites and valid support independently. |
| Acceptance | Each selected sample traces to eligible inputs. Coverage denominators reconcile. Empty scenes are never treated as verified negatives. Independent counts and weighted means match within a declared tolerance. |
| Retain | Acquisition manifest, QA rules and scene reconciliation |

### R15

**[STAC defaults create false precision and biased locations](issue-register.md#r15)**

HIGH · P1 · API lead

Requires [R03](#r03), [R35](#r35), [R46](#r46).

Add versioned per-item STAC validation for IDs, units, nulls, geometry, sector and source location. Keep plume footprint separate from source point. Retain unknown values and rejected reasons.

| Decision input | Requirement |
|---|---|
| Validation | Use versioned provider examples, zero latitude and longitude, a closed square, multipolygon, null geometry, unknown sector, missing uncertainty and mixed-quality batches. |
| Acceptance | Valid zero coordinates survive. No default good label, oil and gas sector, zero estimate or source coordinate is invented. Bad items do not discard valid siblings. Accepted plus rejected plus duplicates equals input count. |
| Retain | Provider schema fixtures and item-level disposition report |

### R14

**[Tasking is disconnected from the plume search](issue-register.md#r14)**

HIGH · P1 · Remote sensing lead

Requires [R12](#r12), [R15](#r15), [R25](#r25).

Separate simulated task requests, actual acquisitions and catalog observations. Implement bounded pagination and a versioned rule for identity, footprint overlap, time separation and coverage.

| Decision input | Requirement |
|---|---|
| Validation | Replay multiple pages with duplicates, a matching overpass, an unrelated year-old scene, a missing page, a late response and no coverage. Check the 22-candidate and 15-task scenario. |
| Acceptance | Only eligible matches link. No simulated task is marked acquired as a real observation. Untasked and unmatched candidates remain explicit. An incomplete catalog never yields an exhaustive or negative result. |
| Retain | Candidate-to-acquisition ledger and coverage summary |

### R16

**[Steel name matches are treated as verified Indian source facilities](issue-register.md#r16)**

HIGH · P1 · Geospatial lead

Requires [R03](#r03), [R31](#r31), [R35](#r35).

Use dated jurisdiction polygons and independently reviewed site geometry, sector, status, ownership and provenance. Treat name-only OSM records as leads. Include waste, coal, agriculture and other credible alternatives.

| Decision input | Requirement |
|---|---|
| Validation | Test border cases, brand substrings, offices, parks, duplicate sites, inactive or unknown operators, overlapping sectors and verified industrial positives. |
| Acceptance | No name-only or centroid-only fixture becomes a verified source. Unknowns stay explicit. Every verified site has evidence of identity, location, sector, validity period and jurisdiction. Relevant alternatives and known coverage gaps are recorded. |
| Retain | Reviewed inventory revision and labeled fixture decisions |

### R17

**[Demo facilities are generated around target signals](issue-register.md#r17)**

HIGH · P1 · Geospatial lead

Requires [R16](#r16), [R13](#r13).

Keep all generated sites fictitious and segregated. Freeze an independent inventory and its selection method before evaluation. Track input lineage to prevent targets from influencing site placement.

| Decision input | Requirement |
|---|---|
| Validation | Compare the supplied, fallback and target-anchored inventories. Run dense, shuffled and empty decoy inventories. Check evaluation exclusions by lineage rather than by name. |
| Acceptance | No plume-derived or candidate-derived site enters evaluation or real reporting. Frozen inventory digest and date precede holdout scoring. All three audit match-count scenarios remain labeled simulations. |
| Retain | Inventory freeze record, leakage checks and decoy results |

## Phase 5 · Validate detection, attribution and flux

### R11

**[Live pseudo-counts are screened twice](issue-register.md#r11)**

HIGH · P1 · Remote sensing lead

Requires [R12](#r12), [R14](#r14).

Define one physical XCH4 residual screen with a forward-only background and a single threshold. Keep counts, standardized score and concentration separate. Retain alternate methods as explicit baselines.

| Decision input | Requirement |
|---|---|
| Validation | Replay the seven-point 8 SD fixture with fixed independent background, flat fields and outliers. Compare old filter, regional threshold, seasonal median/MAD and upwind residuals on common eligible opportunities. |
| Acceptance | A qualifying 8 SD residual survives a 2 SD test without re-standardizing the selected subset. No future samples enter the background. Held-out detection must pass the signed detection criteria before use. |
| Retain | Screening specification, ablation table and blocked evaluation |

### R20

**[No signal can converge to a positive rate](issue-register.md#r20)**

HIGH · P1 · Physics lead

Requires [R35](#r35), [R46](#r46).

Introduce finite, dimensional, geometry and signal-information checks before optimization. Define explicit no-detection, invalid and insufficient-support outcomes. Separate convergence from measurement eligibility.

| Decision input | Requirement |
|---|---|
| Validation | Use zero, near-zero, NaN, infinite, mismatched and sparse arrays plus known positive controls. Repeat the prior zero-field case. |
| Acceptance | Zero input cannot return a positive measured rate or a converged detection. Invalid and insufficient fields yield reason codes without numeric claims. Valid reference cases remain within tolerance. |
| Retain | Input-boundary test report and solver state table |

### R37

**[Short optimization budgets can raise an unbound variable](issue-register.md#r37)**

MEDIUM · P2 · Physics lead

Requires [R20](#r20).

Validate solver budgets and maintain explicit Adam and refinement counters. Re-evaluate the final objective at the returned parameters.

| Decision input | Requirement |
|---|---|
| Validation | Test 0, 10, 3000 and 3001 steps, early convergence, no refinement and exhausted budgets. Compare reported final loss with independent evaluation. |
| Acceptance | Zero budget gives a documented validation outcome. No undefined counters or false convergence. Outer steps respect budget and objective agrees within declared precision. Distinguish internal evaluations from steps. |
| Retain | Optimizer boundary traces |

### R38

**[Zero-rate records can break formatted output](issue-register.md#r38)**

MEDIUM · P1 · API lead

Requires [R20](#r20), [R01](#r01).

Make absent truth, zero truth, zero measurement, invalid fit and no detection distinct in the result schema, serializers, CLI, admin and UI.

| Decision input | Requirement |
|---|---|
| Validation | Render each state with missing uncertainty and zero reference. Compare absolute error and eligibility for percentage summaries across all surfaces. |
| Acceptance | No formatting failures, undefined division, NaN strings or invented percentage. Zero truth has no relative error. Excluded rows and valid denominators reconcile. |
| Retain | Nullability contract and rendering snapshots |

### R18

**[Wind timing, dispersion and stability mismatch](issue-register.md#r18)**

HIGH · P1 · Physics lead

Requires [R12](#r12), [R15](#r15), [R46](#r46).

Select weather by event time, location, effective height and uncertainty. Transform geographic coordinates to a documented wind-aligned frame. Validate stability and source height support. Reject silent substitutions.

| Decision input | Requirement |
|---|---|
| Validation | Test archived wind timestamps, cardinal directions, reversed flow, calm conditions, missing height and C/D mismatch. Reproduce the 30 paired layouts and 50% wind-bias stress. |
| Acceptance | Every accepted fit has traceable, temporally eligible meteorology and correct rotation. Unsupported cases abstain or remain scenarios. Sensitivity results and limitations are recorded by stratum. |
| Retain | Transport audit table, rotation checks and sensitivity plots |

### R02

**[Inversion regenerates its own observations from the answer](issue-register.md#r02)**

CRITICAL · P0 · Physics lead · Phase 1 containment required

Requires [R14](#r14), [R15](#r15), [R18](#r18), [R20](#r20), [R37](#r37), [R38](#r38).

Create distinct provider-rate and independent-estimate products. Preserve original rate and uncertainty with source metadata. Require measured enhancements and a validated observation operator for any independent fit. Isolate synthetic truth in evaluation code.

| Decision input | Requirement |
|---|---|
| Validation | Hold the observed field and wind fixed while varying or removing reference truth and upstream rate. Repeat with no field. Compare to known-origin least squares, alternate transport simulations and independent releases. |
| Acceptance | Changing truth or provider rate cannot alter an independent estimate. Missing fields yield no independent rate. Provider data retain attribution to the provider. Field skill claims require the signed flux gate. Without suitable measurements the independent path stays disabled and unvalidated. |
| Retain | Independence test, measurement contract and method-specific validation record |

### R19

**[Nominal 95% intervals have no validated coverage](issue-register.md#r19)**

HIGH · P1 · Statistics lead

Requires [R02](#r02), [R18](#r18).

Use one consistent observation scale, a justified error model and uncertainty propagation across wind, background, position, transport and correlated errors. Keep provider uncertainty separate. Eliminate arbitrary interval fallback.

| Decision input | Requirement |
|---|---|
| Validation | Replay 80 sweep fits and 90 paired fits. Test unit rescaling, singular or weak information and known-noise controls. Evaluate coverage and width on separately held-out field events. |
| Acceptance | No constant fallback presented as a calibrated interval. Physical results are invariant to coherent unit conversion. Failure gives unavailable. A nominal coverage label requires passing both coverage and width criteria by intended stratum. |
| Retain | Calibration report, empirical coverage, widths and unavailable fraction |

### R04

**[Nearest candidate presented as a confirmed responsible party](issue-register.md#r04)**

CRITICAL · P0 · Geospatial lead · Phase 1 containment required

Requires [R11](#r11), [R14](#r14), [R17](#r17), [R18](#r18).

Rank plausible candidates using verified geometry, event-time wind, sector and competing sources. Add unknown and abstention states. Label nearest distance as distance only. Require independent review for identity.

| Decision input | Requirement |
|---|---|
| Validation | Blind tests on surveyed sources, unknowns, ambiguous co-location, upwind decoys, stale sites, shuffled inventory and geolocation perturbations. Compare to nearest-only and no-attribution baselines. |
| Acceptance | A nearby site alone never establishes responsibility. Ambiguous or missing evidence yields unknown. Any identity claim needs independent verification and the signed attribution gate. Include abstentions and unmatched events in evaluation. |
| Retain | Candidate evidence packets, blind adjudications and risk-versus-coverage results |

## Phase 6 · Rebuild reporting and delivery

### R21

**[Repeated instantaneous rates charted as monthly tonnes](issue-register.md#r21)**

HIGH · P0 · Analytics lead · Phase 1 containment required

Requires [R03](#r03), [R07](#r07), [R14](#r14), [R02](#r02).

Separate event counts, instantaneous kg/h and integrated tonnes. Deduplicate by acquisition and event revision. Integrate only over supported durations in UTC and preserve missing periods.

| Decision input | Requirement |
|---|---|
| Validation | Replay the same 708.34 kg/h three times, integrate 100 kg/h over one verified hour and over a month boundary, and include unknown duration and data gaps. |
| Acceptance | Repeated ingestion leaves one event and no unsupported mass. The one-hour fixture gives 0.1 t. Month partitions conserve total mass. No insertion-time aggregation or conversion of missing periods to zero. |
| Retain | Dimensional tests, query reconciliation and chart snapshots |

### R22

**[Mixed proxies and mock values labeled methane concentration](issue-register.md#r22)**

HIGH · P0 · Frontend lead · Phase 1 containment required

Requires [R11](#r11), [R12](#r12), [R36](#r36).

Use separate map contracts and legends for concentration, residual score, density, coverage and simulations. Carry dates, valid support, source kind and a fixed comparable scale. Clear stale layers on error.

| Decision input | Requirement |
|---|---|
| Validation | Exercise measured, simulated, missing, delayed and out-of-order responses in both map modes. Replay the 518-contribution fallback and hard-coded mock statistics. |
| Acceptance | Only verified XCH4 can display ppb. No mixed proxy or mock concentration is shown as current. The active period, provenance and legend agree on every layer. Missing remains visible. |
| Retain | Map contract fixtures and browser snapshots |

### R23

**[Annual projections assume continuous emission](issue-register.md#r23)**

HIGH · P1 · Statistics lead

Requires [R19](#r19), [R21](#r21).

Separate conditional annual scenarios from inventories. Record duration basis, persistence sampling, uncertainty, factor source, horizon and methane type. Require verified evidence before inventory aggregation.

| Decision input | Requirement |
|---|---|
| Validation | Compare one hour and continuous-year scenarios at 100 kg/h. Vary duty cycle and climate factor. Test missing factor metadata and unknown duration. |
| Acceptance | One hour gives 0.1 t and a labeled 8,760-hour scenario gives 876 t. A single observation cannot become annual measured mass. No CO2e claim without a documented conversion basis. |
| Retain | Scenario calculations and inventory eligibility tests |

### R34

**[Partial result pages and inconsistent radius selection](issue-register.md#r34)**

MEDIUM · P1 · API lead

Requires [R35](#r35), [R06](#r06).

Provide typed paginated responses with continuation, totals and stable order. Align radius_km and its defaults. Let consumers request the next page or state that results are partial.

| Decision input | Requirement |
|---|---|
| Validation | Test populations of 0, 1, 50, 51 and 151, equal sort keys, interrupted pagination and two different radii including a boundary site. |
| Acceptance | Each intended item appears exactly once in complete results. Partial lists are identified. Server, map, alerts and reports agree on totals and distances. No silent radius substitution. |
| Retain | Client and server contract report |

### R44

**[Top-emitter order and denominators are inconsistent](issue-register.md#r44)**

MEDIUM · P2 · Analytics lead

Requires [R25](#r25), [R11](#r11), [R34](#r34), [R21](#r21).

Retain annotated ranking through serialization with deterministic ties. Distinguish analyzed, flagged, tasked, confirmed and eligible counts. Define how severity relates to task eligibility.

| Decision input | Requirement |
|---|---|
| Validation | Use top facilities whose IDs reverse rate order, ties, empty collections, the 4σ critical-but-unflagged case and a fixture with 171 scored and 5 flagged. |
| Acceptance | Top five follow the defined measure and stable tie-breaker. Dashboard shows five flags, not 171 events. Critical-but-untasked is explained. Empty schema retains all documented keys. |
| Retain | Query-to-UI ordering and denominator tests |

### R26

**[Alerts and case states do not reflect evidence](issue-register.md#r26)**

HIGH · P1 · Frontend lead

Requires [R22](#r22), [R25](#r25), [R34](#r34), [R44](#r44).

Define separate versioned severity, task priority, review state and case status. Store reviewed transitions, actor and time. Scope read state by user. Align overlays to the requested interval.

| Decision input | Requirement |
|---|---|
| Validation | Render every severity including Severe, Moderate and Low, inactive sites, unknown risk, two users, no eligible events, time changes and an unresolved low-priority case. |
| Acceptance | Labels and counts agree with server decisions. No automatic resolution or default low risk. Only authorized recorded transitions change case state. No silent overlay-date mismatch or cross-user read state. |
| Retain | State transition log and end-to-end UI matrix |

### R28

**[Untrusted narratives lack evidence validation](issue-register.md#r28)**

HIGH · P1 · Reporting lead

Requires [R24](#r24), [R27](#r27), [R33](#r33), [R02](#r02), [R04](#r04).

Build a deterministic fact table with evidence IDs. Optional drafting consumes approved fields and returns a checked claim structure. Minimize external context and constrain links, retention and provider versions.

| Decision input | Requirement |
|---|---|
| Validation | Compare template-only and each enabled provider on frozen facts, missing sources, ambiguous names, conflicting evidence, irrelevant retrieved content and provider outages. Use blind claim-level review. |
| Acceptance | All delivered factual statements resolve to approved supporting evidence and the correct entity. Unsupported or conflicting content is blocked. No unauthorized disclosure. Unvalidated providers stay disabled. |
| Retain | Claim-to-source review and provider evaluation by version |

### R05

**[Unsubstantiated regulatory conclusions reach named reports](issue-register.md#r05)**

CRITICAL · P0 · Compliance lead · Phase 1 containment required

Requires [R06](#r06), [R24](#r24), [R28](#r28), [R23](#r23), [R04](#r04), [R26](#r26).

Require reviewer approval of a specific immutable revision. Verify entity, jurisdiction, rule text and version, applicability, time basis, observed evidence and uncertainty before any regulatory determination. Separate informational output.

| Decision input | Requirement |
|---|---|
| Validation | Test synthetic, disputed, missing-rule, expired-rule, wrong-sector and changed-evidence cases plus a fully documented fictional case. Try publication of an obsolete approval in an isolated environment. |
| Acceptance | No unapproved, simulated, mismatched or unsupported named allegation or exceedance is released. A rate cutoff alone never implies violation. Evidence changes invalidate approval. Every authorized export has reviewer, time and digest. |
| Retain | Decision log and signed release checklist |

### R08

**[Unverified candidates including demo repeats reach SMS dispatch](issue-register.md#r08)**

HIGH · P0 · Platform lead · Phase 1 containment required

Requires [R05](#r05), [R30](#r30), [R27](#r27).

Use an approval-bound transactional notification outbox. Separate demo sinks, deduplicate event, revision, recipient and channel, enforce consent, expiry and spend limits, and reconcile uncertain delivery before retry.

| Decision input | Requirement |
|---|---|
| Validation | Use a fake transport for duplicate jobs, expired approval, revoked consent, timeout after acceptance, worker restart and rejected or synthetic drafts. |
| Acceptance | Zero operational messages for ineligible cases. One intended delivery per authorized fixture across retries. An ambiguous response enters reconciliation without blind resend. No live message during acceptance tests. |
| Retain | Outbox ledger, delivery simulation and budget checks |

## Phase 7 · Prove operational readiness

### R41

**[Global materialization and nested lookups scale with history](issue-register.md#r41)**

MEDIUM · P2 · Platform lead

Requires [R30](#r30), [R34](#r34), [R44](#r44).

Use indexed geographic prefilters followed by exact distances, bounded viewport queries, batched reads and writes, and compact job progress. Preserve ordering and parent relations.

| Decision input | Requirement |
|---|---|
| Validation | Compare indexed and exhaustive results at boundaries and ties. Test agreed peak volume, history growth and concurrent polling, including the audit scenario of 50 plumes and 100,000 candidate sites. |
| Acceptance | Reference matches and ordering agree. Query counts, p95 latency, memory, queue age and provider costs stay below pre-agreed ceilings. Overload returns a bounded response without data loss. |
| Retain | Capacity report, query plans and resource profiles |

### R45

**[Unreferenced helpers and tracked generated metadata complicate maintenance](issue-register.md#r45)**

LOW · P3 · Platform lead

Requires [R42](#r42), [R35](#r35).

Inventory external callers before deprecating unused helpers. Fix return annotations, reject unsupported formats explicitly and remove generated cache entries from tracking in the future change.

| Decision input | Requirement |
|---|---|
| Validation | Check all public helper imports and return shapes. Load supported fixtures plus unsupported GeoJSON or extensions. Run a clean build and inspect tracked outputs. |
| Acceptance | No unsupported input silently creates simulated facilities. Public signatures match actual values. No tracked build cache regenerates a source diff. Documented consumers continue to work or have migration notes. |
| Retain | Compatibility report and clean-tree evidence |

### R43

**[Notebook and benchmark documentation describe a different run](issue-register.md#r43)**

MEDIUM · P2 · QA lead

Requires [R42](#r42), [R45](#r45), [R01](#r01), [R19](#r19), [R04](#r04), [R05](#r05).

Build the notebook and examples from the same versioned fixtures and configuration. Resolve plumes by ID. Derive documentation parameters and benchmarks from run manifests and label historical examples.

| Decision input | Requirement |
|---|---|
| Validation | Execute all cells from a clean disconnected environment, including former failure at cell 12. Shuffle plume order and regenerate the documented CLI and worker summaries on a second installation. |
| Acceptance | All supported examples run offline with no secrets or external effects. Inputs, outputs, solver settings, units, exclusions and limitations match archived manifests within stated tolerance. No unverified field claim. |
| Retain | Executed notebook, documentation diff and independent replay package |
