# Phase 1 verification record

**Hold in force · Phase 2 blocked · 30 December 2026**

Codex performed the local checks on this checkout through `a3abcd1`. All 13 [P0 containment checks](../audit/REMEDIATION-PLAN.md#containment) passed within the scope below. The seven critical findings are the first seven rows. The original tracker is preserved as a planning baseline. Only R10 and R27 have their permanent work scheduled here. Scientific validation, service reopening and the other permanent repairs remain outstanding.

## Acceptance checklist

The test names below identify [Django regressions](../server/api/tests.py). Browser checks use the [production build harness](check_ui.py). Custody checks use the [read-only verifier](verify_evidence.py). Each row is a local technical result pending independent acceptance.

| ID | Result | Verification and retained restriction |
|---|---|---|
| R01 | Pass | `test_fixed_and_failed_fits_are_never_published` returned unavailable for both outcomes. No fixed estimate escaped. Stale workers returned unavailable, API results were denied and stale browser results stayed hidden. Old logs are unreliable for evaluation. |
| R02 | Pass | A rate without a field was rejected before acquisition or fitting. The demo used separate generated receptors and passed no truth argument to the fit. No independent rate, error or interval was published. No observed write was possible through Django. |
| R03 | Pass | `AcquisitionHoldTests` distinguished empty, failed and malformed catalog, wind, satellite and inventory cases. No automatic simulation or CSV substitution occurred. Even valid concentration samples were refused as a count product. All existing history stays quarantined. |
| R04 | Pass | The zero-distance fixture with a named facility, high rate and unsupported conclusion could neither enter a report nor escape through the API. Worker, CLI and browser showed unknown attribution. No proximity accuracy badge was rendered. |
| R05 | Pass locally | Verified 14 file drafts and 11 database report records individually against private digests and quarantine dispositions. The counts may overlap in content. Approval, report generation, batch generation, retrieval and exports are blocked. The browser offered no downloads. External copy review is pending. |
| R06 | Pass | The Django test client exercised 24 paths with five methods each over simulated HTTPS. All 120 responses were 503 with no-store, empty reports and null rate. Database access was forbidden by SimpleTestCase. No thread or HTTP send occurred. Both seed commands refused normal and clear modes. Keep shared access offline. |
| R07 | Pass | Rebuilt the run and parent ledger in memory, checked the complete private ledger and compared all nine current table exports byte for byte with the initial capture. Synthetic rows independently exercised duplicate IDs, orphan parents, null links and cross-run links. No original row was repaired or deleted. |
| R08 | Pass locally | Repeated demo callbacks, live and invalid jobs and failed computation remained disconnected. Single, summary and batch SMS calls were suppressed. Zero Twilio clients, retries, HTTP sends or dispatch threads in the respective tests. Pending external deliveries remain unverified and must stay isolated. |
| R09 | Pass | `test_post_compute_storage_failure_is_never_success` injected a database error after a simulated calculation. The CLI returned simulation_failed without raw details. Worker and result endpoints stayed unavailable. The browser ignored a cached completed result. No live database fault was induced. |
| R10 | Pass | [Inventory](claims.csv) records withdrawals and missing evidence. Source, active guides and built assets passed the claim scan. All 66 browser renders matched the offline copy. No claim renderer exists during the hold, even for a payload marked approved. Historical documentation is access restricted. |
| R21 | Pass | Three identical rate submissions and three direct summary and trend checks exposed no monthly mass, counts or event series. The browser ignored three cached rates. Aggregation stays off. |
| R22 | Pass | With no provider available, the fallback returned 503 without points or statistics. Browser checks rejected stale concentration and showed unavailable source and observation time. The production bundle does not mount the legacy map. |
| R27 | Pass | Both entry points recorded equal redacted policies for equivalent modes. Tests covered omitted, conflicting and explicit requests, high fitted rate, absent or forbidden provider and stale direct calls. No client construction, requests or fallback calls occurred. See the matrix below. |

## Policy and test evidence

| Invocation | Recorded mode | Model, search, notification, persistence, reporting and live provider flags | SDK constructions | SDK calls |
|---|---|---|---:|---:|
| CLI simulation and demo callback | demo | All false | 0 | 0 |
| CLI live and live callback | blocked | All false | 0 | 0 |

The worker never runs the simulation. The CLI demo exited 0 with 171 fixture rows and 5 fixture flags, an unpublished fit and unavailable operational status. Live mode exited 1 with no simulation. These are fixture diagnostics. They provide no performance evidence.

The backend suite passed 14 tests. The Vite build succeeded. Chromium rendered 11 paths at two widths with three evidence states each, missing, expired and outside scope. Browser requests were intercepted and served from local build bytes. There were zero unexpected requests, downloads or browser errors. Retained desktop and mobile captures show the [landing page](evidence/landing-1280.png) ([mobile](evidence/landing-360.png)), [reports](evidence/reports-1280.png) ([mobile](evidence/reports-360.png)) and [map](evidence/map-1280.png) ([mobile](evidence/map-360.png)).

## Evidence custody

Original code revision `fb56c7f` and audit baseline `b499756`. The private capture at 2026-12-30 15:23:26 UTC contains 146 archived files including all 116 inventory entries. The original audit files, local historical documentation, drafts and dataset files were compared again. The previous frontend build is archived. The current build displays only the hold.

The private manifest SHA-256 is `203d57c3b2c3d2a28eacea7f93b123f92bdc62d8c10d022cf7d478036a9efdb5`, pinned in Git at `784f287`. The manifest binds the original files, draft dispositions and local history snapshot. The private ledger holds actual run IDs, parent relationships and reconciliation details. Do not commit these files.

| Snapshot table | Rows | Snapshot table | Rows |
|---|---:|---|---:|
| Pipeline runs | 53 | Facilities | 885 |
| Methane hotspots | 342 | Detected hotspots | 171 |
| Plume observations | 109 | Tasking requests | 15 |
| Attributed emissions | 276 | Inversion results | 0 |
| Audit reports | 11 | | |

The ledger found 273 cross-run links, 197 null parent links, zero dangling non-null links and zero duplicates among the checked primary and business identifiers. Null links may be optional. Nine runs were marked running at capture. Keep those records unchanged. No project-specific running process or scheduled task was identified in the local inspection. This cannot establish queue state elsewhere.

The original report and documentation directories and ignored `.phase1-private` directory were restricted locally to the Windows account and SYSTEM. The original directory permission records are in the private archive. Access rules were verified across 224 entries. The 150 private files were marked read-only. These controls are machine-local. Git pins the content digest for later detection of changes. Privileged users can reverse filesystem attributes, so independently controlled immutable retention remains unverified.

## Reproduction and release decision

Use the [backend test instructions](../server/README.md) and [frontend build instructions](../frontend/README.md) with installed dependencies. From the repository root run `python containment/check_ui.py` with Playwright Chromium and `python containment/verify_evidence.py --fixtures-only` for the synthetic ledger. The local custodian can run `python containment/verify_evidence.py` to check the archive and add `--compare-local` for the read-only local database comparison. Never rerun capture on the modified tree. Do not publish the repository, old builds or dormant modules.

**Independent release owner signature and date — pending.** The owner must review all 13 rows and the manifest custody record, determine whether any shared deployments, other copies, pending deliveries or prior distributions exist, and assess corrections before signing. Record scope, reviewer, date and decision against this revision. A credential-like example was removed from the current server guide. Earlier revisions remain preserved and require confidential owner review. No credentials were tested against external services, no providers were contacted and no external corrections were sent.

Keep Phase 2 closed and the service disconnected if a check fails, a restriction cannot be verified or the signed decision is outstanding. Do not restore an older operational build as a rollback.
