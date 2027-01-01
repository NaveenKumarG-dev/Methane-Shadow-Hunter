# Phase 4 offline review and pending issues

Checked 2027-01-01 at revision 812e2e8. Deployment remains disabled. All seven Phase 4 findings have offline regression coverage. No product is qualified for scientific evaluation, real attribution, reporting or dispatch. The policies below describe test fixtures only. They do not specify real provider thresholds.

## Verification

- python -B verify.py passed 14 unit, 13 science, 20 contract and 19 SQLite checks. The eight Phase 4 tests are in [test_observations.py](test_observations.py).
- python -B checks/mysql_rehearsal.py passed 19 tests in disposable MySQL 8.0.43. Restore matched all 18 records in 2.16 seconds. Worker exits at import, persistence and finalization produced no duplicate decisions.
- Read-only evidence verification matched 146 archived files, 25 quarantined drafts and nine current tables. Independent SQLite joins matched 53 runs, 273 cross-run links, 197 unlinked rows and all 1,862 quarantine decisions. Zero rows are eligible. See [Phase 3 acceptance](phase3-acceptance-2026-12-31.json) for the mapping digest and owner-directed R07 waiver. Independent sign-off is N/A. No signature was created.

## Product dictionary and discrepancies

| Finding | Fixture and units | Decision and limits |
|---|---|---|
| R13 | India_Methane_Hotspots.csv contains 171 GeoJSON longitude/latitude points in degrees. Count is an undocumented integer. | No reproducible recipe, time window, native resolution, QA or count definition was recovered. The historical 1,281-row example has no matching input. Exclude from benchmarks. |
| R13, R36 | India_Methane_Map.tif and India_Methane_Hotspot_Map.tif share a 295 by 324 WGS84 grid. Continuous units and acquisition times are unknown. Flags are binary. | No snapping or interpolation. Apply inverse native affine and floor to containing cell. Of 522 positive flags, 53 CSV point samples hit positives. One point lacks a continuous value. No equivalence between files is inferred. |
| R36 | 31,151 finite continuous cells and 64,429 missing cells. Dataset mask, numeric nodata and nonfinite values excluded. | Means use valid native pixels. Categorical output uses strict majority with unknown ties. Support is valid pixels divided by full block size, including padding. This is grid support, not geodesic area. No arbitrary reprojection is qualified. |
| R12 | fixture-clear-v1 records UTC pass time, revision, granule, orbit, footprint in decimal degrees, native resolution in metres, fractional support, value and precision in ppb. | For each orbit select maximum clear valid support at the point, then smallest granule ID. Weight by support divided by squared precision. No eligible observations gives a null mean. |
| R14, R15 | fixture-ch4-v1 uses timezone-aware timestamps, CH4 kg/h and longitude/latitude degrees. Only points and rectangular polygon parts are supported. Source point is optional. Native sensor resolution is unspecified. | Coverage is a fraction. Require a clear item, positive support, platform and request identity, target in footprint, and lag from zero to 24 hours inclusive. No simulated task becomes an acquisition. |
| R16, R17 | Fixture sites have dated rectangular extents in longitude/latitude degrees and half-open validity windows. Identity, evidence, operator, status, sector and lineage are required for selection. | District boundary contacts are withheld. Site decisions are simulations. No source responsibility is inferred. |

The [file manifest](../src/fixtures.py) pins the three exports with SHA-256 and normalizes CSV line endings to LF. The current two-sigma replay selects five candidates. The 22-candidate cap test is a separate scenario.

## Fixture reconciliation

- R12 has five distinct orbit opportunities across seven records. Granules a and b contribute, c fails cloud QA, d lacks support, e lacks precision and f overlaps. One repeat of a is excluded. Valid support sums to 1.5. The weighted mean is 1,840 ppb within 1e-9 ppb.
- R15 mixed batch accepts a and b, detects a repeated a and rejects four items for null geometry, wrong units, null emission or negative uncertainty. Unknown quality, sector, source and uncertainty stay unknown.
- R14 two pages contain five records, four unique items and one duplicate. Candidate 0 matches a in simulation. Candidates 1 through 14 are unmatched. Candidates 15 through 21 are untasked. Old, uncovered and spatially unrelated items remain searchable. Incomplete pages suppress all matches.
- R16 and R17 use a synthetic 2024-01-01 census before a 2024-02-01 test cutoff. The three-site snapshot digest is c3381b439a755d73dd8c1a75a0e042a01cccb5c836e80f259304d789d321b639. Coal, waste and agriculture are present. Oil and gas and other industry are gaps. No real holdout was scored.
- The five simulated plumes at 5 km reproduce 0 matches for 55 supplied sites, 1 for 122 fallback sites and 5 for 55 target-anchored sites. Empty, duplicated dense and reversed anchored inputs yield 0, 5 and 5 respectively. These counts measure simulation sensitivity only.

## Remaining work

R13 stays retired unless the original export can be reproduced. R12, R14 and R15 still need documented provider schemas, real observation opportunities, QA, pagination and acquisition evidence before any live integration. The legacy catalog adapter rejects nonempty live results. R16 and R17 still need a dated, independently evidenced inventory with real jurisdiction boundaries, verified coverage gaps and a pre-holdout freeze. The solo R07 waiver does not qualify inventory data. R36 covers native and aligned blocks only.

The following 20 findings have permanent work scheduled after Phase 4 in the [original tracker](../audit/remediation-tracker.csv). Existing containment remains in force.

| Phase | ID | Pending permanent work |
|---|---|---|
| 5 | R11 | Define one physical XCH4 residual screen with a forward-only background and a single threshold. Keep counts, standardized score and concentration separate. Retain alternate methods as explicit baselines. |
| 5 | R20 | Introduce finite, dimensional, geometry and signal-information checks before optimization. Define explicit no-detection, invalid and insufficient-support outcomes. Separate convergence from measurement eligibility. |
| 5 | R37 | Validate solver budgets and maintain explicit Adam and refinement counters. Re-evaluate the final objective at the returned parameters. |
| 5 | R38 | Make absent truth, zero truth, zero measurement, invalid fit and no detection distinct in the result schema, serializers, CLI, admin and UI. |
| 5 | R18 | Select weather by event time, location, effective height and uncertainty. Transform geographic coordinates to a documented wind-aligned frame. Validate stability and source height support. Reject silent substitutions. |
| 5 | R02 | Create distinct provider-rate and independent-estimate products. Preserve original rate and uncertainty with source metadata. Require measured enhancements and a validated observation operator for any independent fit. Isolate synthetic truth in evaluation code. |
| 5 | R19 | Use one consistent observation scale, a justified error model and uncertainty propagation across wind, background, position, transport and correlated errors. Keep provider uncertainty separate. Eliminate arbitrary interval fallback. |
| 5 | R04 | Rank plausible candidates using verified geometry, event-time wind, sector and competing sources. Add unknown and abstention states. Label nearest distance as distance only. Require independent review for identity. |
| 6 | R21 | Separate event counts, instantaneous kg/h and integrated tonnes. Deduplicate by acquisition and event revision. Integrate only over supported durations in UTC and preserve missing periods. |
| 6 | R22 | Use separate map contracts and legends for concentration, residual score, density, coverage and simulations. Carry dates, valid support, source kind and a fixed comparable scale. Clear stale layers on error. |
| 6 | R23 | Separate conditional annual scenarios from inventories. Record duration basis, persistence sampling, uncertainty, factor source, horizon and methane type. Require verified evidence before inventory aggregation. |
| 6 | R34 | Provide typed paginated responses with continuation, totals and stable order. Align radius_km and its defaults. Let consumers request the next page or state that results are partial. |
| 6 | R44 | Retain annotated ranking through serialization with deterministic ties. Distinguish analyzed, flagged, tasked, confirmed and eligible counts. Define how severity relates to task eligibility. |
| 6 | R26 | Define separate versioned severity, task priority, review state and case status. Store reviewed transitions, actor and time. Scope read state by user. Align overlays to the requested interval. |
| 6 | R28 | Build a deterministic fact table with evidence IDs. Optional drafting consumes approved fields and returns a checked claim structure. Minimize external context and constrain links, retention and provider versions. |
| 6 | R05 | Require reviewer approval of a specific immutable revision. Verify entity, jurisdiction, rule text and version, applicability, time basis, observed evidence and uncertainty before any regulatory determination. Separate informational output. |
| 6 | R08 | Use an approval-bound transactional notification outbox. Separate demo sinks, deduplicate event, revision, recipient and channel, enforce consent, expiry and spend limits, and reconcile uncertain delivery before retry. |
| 7 | R41 | Use indexed geographic prefilters followed by exact distances, bounded viewport queries, batched reads and writes, and compact job progress. Preserve ordering and parent relations. |
| 7 | R45 | Inventory external callers before deprecating unused helpers. Fix return annotations, reject unsupported formats explicitly and remove generated cache entries from tracking in the future change. |
| 7 | R43 | Build the notebook and examples from the same versioned fixtures and configuration. Resolve plumes by ID. Derive documentation parameters and benchmarks from run manifests and label historical examples. |

Production cutover, release review, external claims, scheduled jobs, pending notifications and any live provider access remain deferred. No additional owner approval is required for the next offline code work.
