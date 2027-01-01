# Phase 5 scientific acceptance record

**Decision on 2027-01-01** — Offline regression controls only. No field capability has a signed release decision. Deployment, publication, independent flux estimation, attribution and dispatch remain disabled. R07's solo-project waiver applies only to historical reconciliation.

## Findings and acceptance

| Finding | Verified by the offline controls | Remaining condition |
|---|---|---|
| R11 | One strict threshold on XCH4 residuals. Prior-only scene IDs retained. Flat and missing inputs abstain. | No signed sensitivity, precision, coverage or false-alert limits. No independently labeled geographic and future-season holdout. |
| R20 | Zero and near-zero yield no detection. Malformed arrays, unsupported geometry, missing fields and sparse responses yield no rate. A noiseless 36 kg/h control recovers within 0.00001 kg/h in aligned coordinates. | Numerical check passed. The floor is a fixture safeguard, with no instrument detection claim. |
| R37 | Budget and evaluation counters, early termination, exhaustion and post-update objective checked. Stalled refinement exits without a rate. | Numerical check passed. |
| R38 | [Eight snapshots](phase5-render.json) cover reference, estimate, missing interval and solver states. Private serializer, model/admin text, CLI renderer and React server rendering agree. Mixed five-row rehearsal has one eligible and four excluded. | Offline check passed. No public rendering route was mounted. |
| R18 | WGS84 initial bearings rotated to downwind and left-of-flow metres. Cardinal and reversed winds tested. Scenarios record mismatched stability and 50% wind bias explicitly. | Real meteorology, source-height support and regional transfer remain unverified. |
| R02 | Provider fixture preserves identity, timestamp, units, estimate and uncertainty. No solver argument accepts reference truth or provider estimate. Missing fields abstain. An alternate uniform-strip scenario cannot authorize independent output. | No qualified instrument operator or time-matched independent controlled releases. Both provider and independent field skill are unvalidated. |
| R19 | No fitted interval in 170 cases. Consistent scaling and correlated perturbations tested. Weak or singular controls abstain. | No independent calibration events or signed coverage floor and width ceiling. Field coverage and width are undefined. |
| R04 | Distance-only baseline retains unmatched rows. Candidate review requires prior frozen geometry, dates, sector, event wind and uncertainty. Proximity never releases a name. | No independently surveyed blind sample, adjudications or signed harm and coverage limits. |

## Test policies

For R11, a scene must be distinct from the target and available strictly before observation. A minimum of three eligible background scenes is required. The seven original samples use a frozen synthetic background of 1,790, 1,800 and 1,810 ppb. Regional and upwind use sample standard deviation. Seasonal uses median and 1.4826 times median absolute deviation. Upwind membership is supplied by the fixture. All three use a threshold of two scale units. The old second stage uses the seven saved pseudo-counts solely for comparison.

| Method | Input opportunities | Selected | Retained 1,880 ppb |
|---|---:|---:|---|
| Legacy two-stage | 7 | 0 | No |
| Regional residual | 7 | 5 | Yes, 8 SD |
| Seasonal median/MAD | 7 | 3 | Yes |
| Upwind residual | 7 | 5 | Yes |

For R18, archive selection allows 0–30 minutes of age, 5 km separation, equal effective height, matching class C or D, speed at least 0.5 m/s, speed SD at most half of speed and directional SD at most 30 degrees. These bounds apply only to fixtures. The current-weather adapter cannot supply historical fits. Direct model replays use prescribed wind-aligned coordinates, heights and wind scenarios.

For R04, the illustrative 5 km and 30 degree envelope includes corner and position uncertainty. The nearer downwind decoy fails the flow check. The sole consistent site is review-only. Eight negative or ambiguous cases abstain, including empty, stale, reversed, competing, co-located and perturbed inputs. Across those nine cases the named release count is 0/9, equal to the no-attribution baseline. Wrong-name risk conditional on release is undefined. The separate nearest baseline retains all five events even when zero are matched. The synthetic inventory sensitivity is documented in [Phase 4](phase4-offline-2027-01-01.md).

## Solver boundary traces

The exact-start control uses a minimum of 4,000 steps to exercise forced exhaustion. Objective evaluations include the initial and post-update values and internal line-search calls. An exhausted run suppresses its estimate even at zero loss. A separate one-step minimum permits early convergence.

| Budget | Adam | Refinement | Evaluations | State |
|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 0 | Invalid budget |
| 10 | 10 | 0 | 11 | Exhausted |
| 3,000 | 3,000 | 0 | 3,001 | Exhausted |
| 3,001 | 3,000 | 1 | 3,003 | Exhausted |
| 10, early exit | 1 | 0 | 2 | Stationary simulation |

Concentrations are converted to kg/m³ before scaling both sides of the objective by the same observed peak. The numerical floor is 1e-15 kg/m³. Replays check final normalized MSE against a fresh forward evaluation within 1e-12. The Gaussian reference uses the recorded design and seeds. The replay uses a bounded 150 Adam steps and up to 20 refinement steps with a gradient tolerance of 1e-6. This differs from the original optimizer budget. The default demo uses the stricter 1e-8 tolerance and a 5,000-step ceiling. Neither stationarity nor successful replay establishes field accuracy.

## Transport and uncertainty diagnostics

The [scenario ledger](phase5-scenarios.csv) contains 80 sweeps and 90 paired fits over seeds 1100–1129. All 170 numerical fits reached the configured gradient criterion. The independent fixed-origin amplitude calculation agrees with the archived comparator to its stored rounding precision. Both use the same transport family. A separate incompatible strip-shaped field exercises the independent-rate hold.

Mean and maximum absolute percentage errors below compare simulated rates with known positive simulation truth. The bar length represents the fitted mean, one block per two percentage points. C and D denote the prescribed generation and fitting stability classes.

| Scenario | Generated → fit | n | Mean % | Max % | Fixed-origin mean % | Fitted mean error |
|---|---|---:|---:|---:|---:|---|
| cli | D → D | 10 | 9.03 | 31.91 | 2.09 | █████ |
| cli | C → D | 10 | 16.62 | 31.52 | 30.02 | ████████ |
| api | D → D | 10 | 3.09 | 15.63 | 0.96 | ██ |
| api | C → D | 10 | 29.29 | 41.71 | 28.71 | ███████████████ |
| api_control | C → C | 10 | 1.75 | 4.02 | 1.13 | █ |
| wind_bias | D → D | 10 | 52.38 | 73.47 | 50.72 | ██████████████████████████ |
| high_noise | D → D | 10 | 66.63 | 274.29 | 9.78 | █████████████████████████████████ |
| noiseless | D → D | 10 | 0.48 | 2.17 | 0.00 | · |
| paired | C → D | 30 | 22.53 | 45.52 | 33.65 | ███████████ |
| paired | C → C | 30 | 2.87 | 21.82 | 1.20 | █ |
| paired | D → D | 30 | 2.65 | 20.23 | 1.19 | █ |

The 50% wind bias uses 4.5 m/s in place of 3 m/s. High-noise errors exceed 100% on some layouts. No real-world accuracy threshold has been inferred from these results.

The [sensitivity control](phase5_sensitivity.py) makes 128 draws for a fixed-origin noiseless 36 kg/h fixture. Speed and rotation SDs are 0.2 m/s and 3 degrees. Registration SD is 10 m per axis. Dispersion samples C or D with equal probability. Per-receptor and shared 250 m strip noise each use 1% of peak, plus a common background SD of 0.5%. These are illustrative perturbations. Simulated mean 38.409 kg/h, SD 10.566 kg/h and 0/128 unavailable draws. Coherent kg/m³ and µg/m³ conversions match within 1e-10 kg/h. Singular geometry returns unavailable. No nominal intervals were issued in 170/170 cases. Field coverage, width and usefulness remain unevaluated.

## Reproduction and preservation

Code revision 9d2f163. The Windows Python 3.11 environment uses the existing offline dependency lock.

- `python -B verify.py` passed 14 unit, 25 scientific, 22 contract and 20 SQLite tests.
- `python -B checks/mysql_rehearsal.py` passed 20 MySQL tests. The disposable server restored 18 byte-matched records in 3.41 seconds. Worker exits at all three boundaries produced no duplicate decisions.
- `node --test frontend/tests/*.test.js` passed two tests, including private React static markup. The public offline page remains unchanged.
- `python -B -m src.pipeline --demo --no-llm` returned simulation-only with an unpublished fit and no operational products. The seed-42 default used 3,000 Adam steps and three refinement steps. A forced stall exits on the first unchanged refinement.
- `python -B -m checks.phase5_replay build/new-phase5.csv` requires a new destination. Repeated output matched the committed ledger byte for byte, SHA-256 `3bc4eb282be7399564d05aea008fb133a7870b2cefa51a5ead3c2038259308d7` with LF line endings.
- Read-only verification matched all 146 archived files, 25 draft dispositions and nine original table exports. The independent SQLite reconciliation reproduced all 1,862 quarantined rows and the [Phase 3 digest](phase3-acceptance-2026-12-31.json). No deployment or release was performed.

## Decision still required

Before field use, define the intended scope, sampling plan, error and harm limits, minimum support, coverage and interval width bounds. Obtain independent observations, surveyed identities, a reviewed inventory and release references. Freeze the protocol before opening any holdout. The project owner and scientific reviewer must record capability-specific decisions under [Section 5](../audit/REMEDIATION-PLAN.md#validation). No sign-off is inferred from these tests.
