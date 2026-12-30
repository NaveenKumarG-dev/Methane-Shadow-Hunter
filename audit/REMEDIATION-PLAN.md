# Methane Shadow Hunter | Phased remediation plan

**Proposed decision — contain all seven critical findings first and keep operational use on hold.** Start by preventing unsupported claims and external effects, restricting access, and preserving the existing evidence. Rebuild the measurement and decision process only after the run history can be trusted.

**Status** All 46 entries are planned. No fixes, configuration changes, data migrations, service shutdowns, notification changes or external actions have been performed. The proposals refer to revision `fb56c7f056162c877e3155e325a1149a343a9985` and the [independent audit](REPORT.md).

[Work packages and tests for all 46 entries](REMEDIATION-WORK.md) · [Filterable remediation tracker](remediation-tracker.csv) · [Original issue register](issue-register.md) · [Audit evidence](REPRODUCE.md)

## 1. Delivery sequence

The audit priorities remain unchanged. Phase 1 contains all 13 P0 findings. The permanent repairs for some of those findings depend on later work, so the interim restrictions stay in force until their acceptance tests and any applicable release gates pass. R46 is a passing numerical control to preserve. It is included in the 46-entry total.

| Phase | Main decision | Permanent work packages | Exit allows |
|---|---|---|---|
| 1. Containment | Can the team inspect the system without compounding harm? | R10, R27 plus interim controls for the other 11 P0 items | Restricted offline work only |
| 2. Foundations | Can the team test, authorize and recover a change? | R32, R39, R40, R33, R29, R06, R31, R35, R42, R46 | Isolated integration environment |
| 3. Evidence integrity | Can every output be traced to the run that produced it? | R07, R03, R25, R09, R01, R24, R30 | Reconciled replay on disposable copies |
| 4. Observation quality | Can a measurement be distinguished from missing coverage or simulation? | R13, R36, R12, R15, R14, R16, R17 | Frozen research inputs for approved studies |
| 5. Scientific validity | Which capabilities have independent evidence for their intended scope? | R11, R20, R37, R38, R18, R02, R19, R04 | Qualified products or explicit abstention |
| 6. Decisions and delivery | Can the UI, reports and notifications communicate only approved evidence? | R21, R22, R23, R34, R44, R26, R28, R05, R08 | Closed rehearsal with fake delivery |
| 7. Release assurance | Can the release be reproduced, monitored and reversed? | R41, R45, R43 plus integrated acceptance | A separate decision on a limited pilot |

There are 2 + 10 + 7 + 7 + 8 + 9 + 3 permanent work packages. Each entry appears once in the [tracker](remediation-tracker.csv), with separate columns for immediate containment and the permanent change. The rows are ordered so every direct prerequisite comes first. The phases are review milestones. Teams may build later components against signed interfaces in isolation while waiting for data. No downstream result can be approved on the strength of a stub.

<a id="containment"></a>
## 2. Phase 1 · Critical issues first

**Proposed leads** The release owner coordinates a scientific lead, service owner, security lead and data custodian. The first joint action is to stop external effects and preserve the existing state. If a shared environment exists, apply restrictions at a boundary the team controls and verify them. If that cannot be done reliably, keep the environment disconnected. Do not assume a live deployment exists. Keep an inventory of affected local artifacts, databases, scheduled work, pending delivery and published copies.

### Seven critical findings

| Finding | Immediate action once authorized | Required containment check | Permanent work |
|---|---|---|---|
| R01 · Research integrity | Stop publishing worker estimates, errors, intervals and success badges. Preserve original console records as unreliable for performance evaluation. | Compare a fixed return value and a failed fit across CLI, worker, API and UI. Each surface must show the actual outcome or an explicit unavailable state. | [Phase 3](REMEDIATION-WORK.md#r01) |
| R02 · Measurement | Restrict generated receptors and truth-conditioned inversion to an isolated simulation context. Suppress independent flux claims on measured runs. | A provider rate without a concentration field yields no independent estimate, error or interval. A simulation cannot enter the observed collection. | [Phase 5](REMEDIATION-WORK.md#r02) |
| R03 · Provenance | Stop automatic substitution of CSV, generated sites, synthetic plumes and default winds on operational paths. Flag records with uncertain lineage for quarantine. | Replay empty, failed and malformed provider responses. Observe zero synthetic rows in operational products and a distinct reason for each unavailable result. | [Phase 3](REMEDIATION-WORK.md#r03) |
| R04 · Attribution | Withdraw named emitter conclusions, responsible-party language and distance-based accuracy badges. Keep spatial matches as private hypotheses only. | A nearest-site-only case produces no named external conclusion, even at zero distance. An unresolved case has an explicit unknown outcome. | [Phase 5](REMEDIATION-WORK.md#r04) |
| R05 · Reporting | Freeze approval, export and distribution of compliance statements. Preserve the 14 known drafts in a restricted evidence manifest. Inventory any other copies before considering corrections. | Every known draft has a recorded disposition and digest. No draft, simulation or unsupported exceedance can pass an external sink. | [Phase 6](REMEDIATION-WORK.md#r05) |
| R06 · Access control | Restrict changes, job execution, exports and report access to isolated authorized operators. If enforceable isolation is unavailable, keep the shared application offline. | Verify the restriction from the service boundary with a local policy test. An unapproved user causes zero writes, queued jobs, deliveries or access to restricted reports. | [Phase 2](REMEDIATION-WORK.md#r06) |
| R07 · Persistence | Pause writes to shared history and suspend destructive refreshes. Take a consistent snapshot and record run IDs, parent links and counts before reconciliation. | On a disposable copy, reconstruct the pre-change ledger and identify foreign parents, duplicate IDs and orphaned results. Keep original rows unchanged. | [Phase 3](REMEDIATION-WORK.md#r07) |

### Six associated high-severity P0 findings

Perform these alongside the critical controls, before allowing any new operational run.

| Finding | Immediate action once authorized | Required containment check | Permanent work |
|---|---|---|---|
| R08 · Alerts | Disable SMS and pending retries for all modes. Isolate queued messages from any replay. | A repeated demo, failed job and unreviewed live fixture produce zero outbound messages or dispatchable queue entries. | [Phase 6](REMEDIATION-WORK.md#r08) |
| R09 · Reliability | Treat missing required artifacts as incomplete. Suppress successful run summaries and derived accuracy until persistence reconciles. | Force a storage failure after computation. Neither the API nor UI may indicate a completed required stage. | [Phase 3](REMEDIATION-WORK.md#r09) |
| R10 · Claims | Withdraw the 94%, 312+, 4.2M and 24/7 claims and untraceable historical benchmarks from active materials. | Check rendered pages, downloads and docs. Historical text is restricted or explicitly marked unsupported wherever retained. | [Phase 1](REMEDIATION-WORK.md#r10) |
| R21 · Units and trends | Remove monthly mass totals computed by summing sampled rates. Suppress aggregates from mixed or duplicate histories. | Three replays of one rate do not create a monthly mass or three distinct events. | [Phase 6](REMEDIATION-WORK.md#r21) |
| R22 · Map integrity | Disable mock and mixed-unit fallbacks in operational concentration layers. Keep explicit time, source and unavailable indicators. | With both providers offline, no default concentration, invented statistics or stale layer appears as current ppb. | [Phase 6](REMEDIATION-WORK.md#r22) |
| R27 · Privacy and control | Default to no model, web search or external enrichment. Fail closed until the effective policy is explicit for each invocation. | Provider spies record zero client creation or requests for disabled functions, including when trigger thresholds are exceeded. | [Phase 1](REMEDIATION-WORK.md#r27) |

**Exit evidence.** A signed 13-row checklist, immutable pre-change manifest, documented access restrictions and isolated sink tests. Any unexplained write, dispatch, synthetic-to-observed transition or unsupported public claim keeps this phase open. Restrict historical material while preserving it. Have the designated owner evaluate any previously distributed material for correction. Contacting third parties requires separate authorization.

**Do not roll back into the unsafe state.** A failed containment change should leave the relevant service offline, read-only or externally disconnected. Restore access only after the control has been independently checked.

## 3. Proposed target architecture and dependencies

Retain Django, the React client, the existing numerical code as a simulation reference and MySQL where they meet the requirements. Introduce boundaries within the existing project first. A separate service for every stage would add deployment work without addressing the evidence failures.

```mermaid
flowchart TD
  UI[React UI] --> API[Authenticated Django API]
  API --> J[Durable job and run ledger]
  CLI[CLI and notebook adapters] --> C[Shared run service]
  J --> C
  C --> P[Validated acquisition adapters]
  P --> A[(Immutable acquisitions and coverage)]
  P --> U[Unavailable or rejected with reason]
  A --> D[Versioned screening and space-time matching]
  F[(Independent site snapshots)] --> H[Ranked hypotheses or unknown]
  D --> H
  A --> Q[Provider rate or independently validated estimate]
  H --> E[Evidence packet]
  Q --> E
  E --> V[Reviewer decision on an immutable revision]
  V --> R[Approved views and exports]
  V --> N[Controlled notification outbox]
  C --> S[Simulation adapters]
  S --> X[(Separate fixtures and simulation outputs)]
  X --> L[Labeled disconnected demo]
```

### Architecture decisions

| Boundary | Proposed design | Primary findings |
|---|---|---|
| Service and policy | One orchestration implementation with injected clock, seed, credentials policy, adapters, repository and rendering. CLI and notebook have no implicit authority to bypass controls. Preserve an explicit exploratory-map product. | R01, R09, R27, R42 |
| Acquisition and evidence | Immutable source ID plus provider revision, event time, ingestion time, footprint, units, QA, content digest and actual source kind. A missing provider creates an outcome with a reason. Simulation ancestry follows every derived object. | R03, R12–R17, R25, R36 |
| Identity | A request idempotency key identifies one attempted operation. A run is a versioned execution. An acquisition can belong to several runs through explicit membership. An event can have several acquisitions. Run-specific children cannot point arbitrarily into another run. | R07, R24, R25, R31 |
| Science | Keep screening, observed plume, source hypothesis, provider rate, independent estimate, measured duration and regulatory finding as separate records. Record uncertainty method, supported domain and abstention reason. Identity is unnecessary for estimating an anonymous plume rate. | R02, R04, R11, R18–R20, R23 |
| Job control | Use a transactionally backed job ledger with bounded workers, leases, deadlines and retry budgets. Start with a database-backed queue if load and recovery tests support it. Add infrastructure only for a measured deficiency. | R08, R09, R30, R41 |
| Decision and delivery | Persist an evidence packet and report revision. Bind approval to the exact digest and authorized audience. An outbox handles approved effects independently of run completion. Model text cannot approve or dispatch anything. | R05, R08, R24, R26–R28 |
| Access and UI | Prefer same-origin browser sessions for the first-party client, with CSRF enforcement, expiry and revocation. Use a separately scoped machine identity only if required. Public reads, if needed, expose approved projections. | R06, R29, R33–R35 |

**Required state distinctions.** Track source origin, acquisition outcome, run status, scientific eligibility, review disposition and delivery state separately. For example, a successful no-coverage query may complete its acquisition stage while leaving detection unavailable. A valid retrieval below threshold may support a screening-negative outcome. Neither proves no emission. A completed run never implies approval. A no-signal or nonconverged fit can be a recorded decision without being a publishable rate.

### Dependency chains that govern sequencing

- **Access and recovery** — R32 enables R39 and R33. Both enable R29, then R06. In parallel, R39 → R40 → R31. A restored MySQL rehearsal and a validated authorization matrix precede shared storage changes.
- **Run truth** — R27, R32 and R35 enable R42. R42 and R31 enable R07. R07 enables R03 and R09. R09 enables R01. The replacement renderer must read the same committed record as the API.
- **Observations** — R03 and R25 lead to R13. R36 and R13 support R12. R12, R15 and R25 support R14. R16 and R13 support R17. Independent validation cannot rely on target-anchored facilities.
- **Science** — R12 and R14 support R11. R18 and the solver safeguards support R02, then R19. R04 needs R11, R14, R17 and R18. The rate and source-identity studies can proceed independently after shared prerequisites.
- **External decisions** — R05 requires report history, attribution review, impact rules, state consistency, access control and narrative checks. R08 also requires R30 and R27. Delivery remains disabled through rehearsal and requires its own authorization after acceptance.

The tracker contains the exact direct prerequisites. Required dependencies may be satisfied by a tested unavailable response for an intentionally disabled optional product. For example, provider-only reports can omit an independent estimate and optional generated prose. This does not close the omitted capability's validation finding. It cannot substitute for access control, trustworthy provenance, event identity or required scientific evidence.

## 4. Phase execution and exit criteria

### Phase 2 · Establish access, testing and recovery

**Leads** QA, security and platform engineering, with the data custodian approving restore evidence.

1. Create an offline suite, a separate MySQL integration environment and clean build profiles. Keep the original audit fixtures unchanged. First show that new regression tests detect the original behavior, then assert the desired outcomes.
2. Agree on the service and input contracts. Resolve mode precedence, disabled provider behavior and supported deployment profiles. Make client and server identity consistent before restoring any application access.
3. Establish a route-by-role matrix and rehearse rollback on a restored database. Preserve basic numerical and coordinate checks before refactoring scientific modules.

| Proposed role | Allowed scope | Explicit separation |
|---|---|---|
| Anonymous | Only deliberately public, approved summaries if any | No operational data, job execution, writing, review or export of restricted facts |
| Viewer | Read assigned approved results | No mutations, provider actions or approval |
| Operator | Submit bounded runs and inspect assigned working data | No approval of own output or direct editing of committed evidence |
| Reviewer | Inspect evidence and approve or reject an assigned version | No silent alteration of inputs or self-approval |
| Administrator | Identity, role, configuration and recovery operations | No implicit scientific sign-off or rewriting history |
| Worker and dispatcher | Separate narrowly scoped identities for stage writes and approved deliveries | A worker cannot grant approval and a dispatcher cannot change the evidence |

**Exit.** Clean startup, zero silent test discovery failures, passing allowed and denied action tests, no unredacted canaries, supported dependency manifests, numerical controls and timed restore evidence. If any fail, keep the legacy environment contained and use disposable fixtures.

### Phase 3 · Repair evidence and run history

**Leads** Data engineering and platform engineering, with independent QA reconciliation.

Use an additive migration and staged cutover. Avoid a destructive cleanup or global key rewrite.

1. **Inventory.** Capture a read-only snapshot, schema, migration state, hashes, counts, repeated IDs, missing parents and known report copies. Establish the original run-level ledger. Count a legacy record as unverified when its origin cannot be shown.
2. **Expand.** Introduce versioned acquisitions, run memberships, stage results, event associations, report revisions and separate simulation storage. Add constraints and deterministic replay keys. Preserve old fields read-only during transition.
3. **Reconcile.** Classify each original record as verified, simulated, duplicated with an explicit canonical reference, ambiguous or irrecoverable. Preserve raw IDs and all evidence for the decision. Never infer observation from a requested live mode, a facility name or a missing simulation flag. Do not fabricate overwritten reports.
4. **Shadow replay.** Compare old and proposed reads on a disposable copy. Run the three-run scenario, duplicate and concurrent submissions, worker termination and failed persistence. Keep notifications and model calls disconnected.
5. **Promote.** Switch reads only after record counts and parent checks reconcile. Retain the source snapshot and migration mapping through the approved retention period. If reconciliation fails, revert reads to the last safe view, halt new writes and preserve the new ledger for diagnosis.

**Exit.** Every legacy row is accounted for or explicitly quarantined. No foreign run-specific parents, unexplained duplicates, mutable historical revisions, substituted display values or missing required stage records appear in acceptance fixtures. The original five eligible fits must reconcile to five saved decisions in the simulation test. Restore has been independently rehearsed.

### Phase 4 · Qualify observations and inventories

**Leads** Remote sensing, geospatial and data engineering.

Run three parallel workstreams after the input and identity contracts are stable. Reconstruct or retire the bundled exports, qualify provider records and observation coverage, and curate a site inventory independently of detection targets. Publish a data dictionary for each accepted product, including time, native resolution, valid-area support, coordinate convention, units and permitted use. Keep unrelated catalog observations searchable without representing them as follow-up acquisitions.

**Exit.** Every eligible sample is traceable to a quality decision and observation opportunity. Unavailable observations are distinguished from negative screens. Pagination and page failures reconcile. Spatial tests preserve valid support. Independent site snapshots are frozen before holdout scoring. Missing provider documentation or export history limits the affected product to fixtures. No silent promotion is allowed.

### Phase 5 · Validate detection, attribution and flux

**Leads** Scientific lead, remote sensing, physics and independent statistical reviewer.

Start with a provider-rate product that displays a provider's estimate and uncertainty exactly as supported. Develop independent inversion only if an observed enhancement field, observation operator and external truth exist. Test the source hypothesis and detection process independently of both rate methods. Keep the existing Gaussian simulator as a numerical reference.

**Exit.** All internal controls pass and a signed decision exists for each capability in Section 5. An unevaluated capability stays off. A workflow can advance to isolated reporting rehearsal with unavailable states, but field claims remain blocked until the relevant study passes.

### Phase 6 · Rebuild reporting and delivery

**Leads** API, frontend, reporting and compliance, with security reviewing every new action.

Adopt separate schemas for concentrations, event counts, rates, mass, scenarios, confidence and case state. Replace mixed map fallbacks and calendar-rate sums. Reconcile every label and denominator against the server. Generate deterministic evidence-bound drafts first. Evaluate model enrichment separately. Require independent approval of the exact revision and use a fake transport for the entire acceptance exercise.

**Exit.** Browser fixtures, API and exports agree on units, dates, source, counts, evidence and unavailable outcomes. No unsupported identity, legal conclusion, total or generated statement passes a release check. No real SMS is sent. Repeat and uncertain delivery simulations reconcile without duplicate dispatch. If any fail, withdraw affected projections and return them to internal draft status.

### Phase 7 · Prove operational readiness

**Leads** Platform and QA, with separate scientific, security and operational approvals.

Rebuild from pinned artifacts on another supported machine. Run notebook, documentation, clean MySQL migration, backup restoration, restart, end-to-end browser, access, capacity and rollback suites. Compare indexed and exhaustive geographic results. Document support limits, operator actions and alert ownership. Remove obsolete paths only after compatibility checks.

**Exit.** A reviewer independent of the implementation can reproduce the accepted evidence. Every P0 risk is resolved for the proposed scope. Excluded capabilities are technically blocked, separately tracked and never counted as validated. All applicable P1 controls and validation requirements are accepted. P2 blockers to scale or benchmark publication are resolved before those uses. Document residual risk, excluded capabilities and revalidation date. Passing these checks permits a pilot decision only.

<a id="validation"></a>
## 5. Validation and scientific acceptance

### Prerequisites to a field claim

Begin obtaining approved reference data and planning independent adjudication as soon as containment is verified. These are likely schedule constraints. No live retrieval, new data collection, paid service or contact with third parties is part of this planning deliverable.

Before opening any final holdout, the product owner and scientific reviewer must record the intended decision, geographical scope, seasons, source sectors, minimum event rate and duration, acceptable error and harm, review capacity, confidence level and minimum sample support. A missing criterion or underpowered stratum results in **insufficient evidence** for that use. Rounding, cutoffs and exclusions must be frozen before the final evaluation.

Use the following proposed decision rules. The audit has no basis for choosing the team's operational false-alert tolerance or maximum permissible rate error. The plan therefore specifies how to decide against approved limits, without inventing those limits or using observed test results to choose them.

| Capability | Required validation design | Proposed acceptance rule |
|---|---|---|
| Coverage and detection · R11–R15 | Enumerate opportunities, missed overpasses, QA exclusions, confirmed events and independently verified negatives. Include a probability sample of unflagged cases. Compare catalog-only, simple threshold, local seasonal and wind-aware baselines at equal follow-up budget. | Lower confidence bounds for sensitivity and precision reach the signed minima. Upper bound on false alerts per monitored site-month stays below the agreed burden. Coverage meets its minimum. A more complex method requires a predeclared benefit over the simpler comparator. |
| Transfer across regions and time · R11–R18 | Group by event, facility, scene and overlapping time. Hold out buffered geographic regions and a later unseen season. Freeze site inventory and available-as-of background at prediction time. Preserve unverified cases and account for verification sampling. | Each advertised region, season and rate band has enough independent support and meets the predeclared minimum. A pooled result cannot rescue a failing stratum. Narrow the supported scope and test the exclusion in product logic. |
| Attribution · R04, R16–R18 | Use surveyed sources, multiple plausible sites, unknown sources, decoys, overlapping plumes, geolocation perturbations and wind error. Measure top-one correctness, false attribution, unknown rejection, abstention and site coverage. | Upper confidence bound for wrong named attribution meets the signed harm limit and lower bound for correct attribution meets the required minimum at the agreed coverage. Abstaining on everything cannot pass. No named release without separate verification. |
| Flux · R02, R18–R20, R37–R38 | Verify provider and independent products separately against time-matched independent truth. Include zero release, near-limit, intermittent and high-rate events. Use alternate transport physics, instrument sampling and a fixed-origin reference where appropriate. | Bias interval lies within the allowed signed range. Upper confidence bounds for MAE and tail error meet their limits. No-release tests meet the false-positive budget. No independent fit without a valid observation field. Report zero-reference errors separately. |
| Uncertainty · R19 | Check coverage, width and availability by wind, rate, geography and sensor. Include correlated noise, retrieval errors and uncertain background. Use independent events, not repeated receptors. | For a nominal 95% interval, the lower confidence bound on coverage must clear the predeclared coverage floor and width must meet its usefulness ceiling. A missing calibration study suppresses the nominal label. Neither arbitrary bands nor unbounded intervals qualify. |
| Duration and impact · R21, R23 | Blindly compare estimates against time-resolved duration references. Check single-event, overlapping windows, irregular monitoring, interrupted release and missing-data cases. | Supported integrated mass conserves units and time across partitions and meets the signed mass-error limit. Insufficient duration evidence yields a labeled scenario or unavailable. Climate factor and time horizon are mandatory. |
| Decisions and text · R05, R08, R24, R26–R28 | Compare structured facts, deterministic drafts and optional models with blinded reviewer adjudication. Include conflicting identity or evidence, changed approvals, wrong jurisdiction and duplicated retries. | Zero unsupported named or regulatory conclusions in acceptance fixtures, zero unauthorized dispatches and complete claim-to-evidence mapping. Any failing provider or template remains disabled. A qualified reviewer approves actual determinations individually. |

Use proposed 95% confidence bounds unless the study protocol specifies a different level before data inspection. Size each study using the target precision, relevant effect size and expected clustering or attrition. Estimate uncertainty over independent sites, events and time blocks. Compare models on paired held-out opportunities and specify primary metrics and treatment of repeated comparisons. Report denominators, missingness, abstentions, subgroup results, distributions and failed experiments. An inconclusive result does not authorize a claim. A revision after inspecting the holdout requires a new independent test set or a prospectively agreed reassessment design.

### Regression suite tied to the audit

| Existing evidence | Future acceptance test | Expected outcome |
|---|---|---|
| [Three worker runs](worker.json) | Replay one forced outage and two repeat requests, then exercise eligible simulated fits separately. | Zero simulated records in observed products. No foreign run-specific parents. No missing required decisions. No report overwritten or duplicate notification. |
| [Captured solver return values](worker.json) | Feed the fixed five-result record through each renderer. | Mean absolute percentage error is 19.902% before rounding. If the solver later changes, a new run must agree with its own committed results. The historical number is a display fixture, never a target accuracy. |
| [CSV and provider edge cases](observations.json) and [grid checks](checks.json) | Re-run invalid counts, null geometry, zero coordinates, missing wind, all-zero fields and projected rasters. | Valid zero coordinates survive. Invalid evidence is rejected or unavailable. A zero field cannot become the prior 35.9997 kg/h positive measurement. |
| [Threshold and inventory experiments](thresholds.csv) | Repeat the nine thresholds, three inventories and five radii as a diagnostic. Test equal input opportunities under the replacement method. | Differences are explained by policy and coverage. No optimization toward higher match counts. No planted sites in evaluation. |
| [80 numerical cases](fits.csv) and [90 paired fits](replicates.csv) | Re-run matched and mismatched conditions with recorded seeds. Add independent truth and different forward physics separately. | Convergence, truth availability, error and interval validity remain distinct. Wind and stability sensitivity are measured, unsupported conditions abstain, and synthetic recovery cannot authorize a field claim. |
| [Notebook replay](replay.json) and [frontend build](frontend-build.txt) | Run all supported examples, production build and actual browser contract tests on a clean host. | No missing model configuration attribute, uncontrolled network effects, silent truncation or disagreement between UI and committed decisions. A successful build alone is insufficient. |

The audit's original snapshot checks intentionally preserve evidence of defects. Future acceptance tests should assert corrected behavior in a separate suite. Never overwrite the audit baselines to obtain a pass.

## 6. Release, monitoring and rollback

### Separate approval by use

| Intended use | Minimum evidence | Restrictions |
|---|---|---|
| Internal simulation | Containment plus tested isolation, fictitious sites, truthful displays and repeatable execution | Disconnected demo only. No real operator attribution, operational SMS or compliance export. |
| Restricted research | Qualified input manifests, trusted run history, approved access and visible product limitations | No public claims, automatic decisions or mixing of retrospective and observed data. |
| Prospective shadow pilot | Integrated Phase 7 rehearsal and explicit approval for each enabled function. A reference-collection study requires its own approved protocol if validation is still pending. | Named cohort and time limit. No consequential action. Unvalidated outputs stay blinded or restricted to study staff. |
| Operational monitoring | Scope-specific validation, successful shadow review, supported service limits, authorization, recovery and operational sign-off | Roll out by supported region and capability. Suspend any product whose scope or data contract changes. |
| Regulatory release or real notifications | Separate qualified review of jurisdiction and methodology, evidence and recipient authorization, revision-specific sign-off and proven delivery controls | No automatic enablement from an engineering milestone. Unverified source identity or legal applicability blocks release. |

### Operational readiness contract

Before a pilot, define peak concurrent users and jobs, daily observation volume, geographic footprint, history size, p95 latency, job deadline, maximum queue age and memory, provider quotas, permitted spend, recovery time and permissible data loss. Record an owner and measured threshold for each. An unset threshold cannot be treated as a passing result.

| Trigger | Immediate response once operational | Condition to restore |
|---|---|---|
| Mixed provenance, invalid parent, display mismatch, unauthorized action, duplicate operational effect or unsupported allegation | Stop affected writes, publication and delivery. Preserve the request, run and revision manifests. Restrict the suspect interval and determine scope. | Reconcile all affected IDs, rerun targeted and integrated tests and obtain independent owner approval. |
| Coverage, quality, drift, false-alert, calibration or identification limit breached | Disable the affected product or region. Retain explicit unavailable states and study-only evidence. | Requalify the upstream data and pass independent validation for the changed scope. |
| Worker backlog, resource or cost ceiling exceeded | Reduce admission, expire stale jobs under policy and pause optional integrations. Retain committed work and receipts. | Clear the backlog, reconcile incomplete jobs and repeat the capacity test within limits. |
| Migration or release regression | Halt promotion, preserve post-cutover records and switch to a compatible last-known-safe reader or restricted read-only view. Never restore a previously unsafe publication path. | Rehearse recovery, reconcile writes since snapshot, verify integrity and approve a controlled re-entry. |

### How to close a finding

Use the [tracker](remediation-tracker.csv) as a planning baseline. During future implementation, record a named accountable owner, independent reviewer, code and data revisions, test identifiers and results, evidence location, residual risk, scope and decision date. Distinguish **planned**, **contained**, **implemented**, **verified**, **accepted** and **blocked**. A capability deliberately retired requires removal from enabled routes, claims and downstream consumers, a regression test preventing accidental reactivation and a recorded scope decision. Retirement is never evidence of measured performance.

Security signs off on permissions and data handling. The data custodian owns reconciliation and restoration. Independent science and statistics reviewers own performance acceptance. The compliance reviewer owns external findings. The release owner records the combined decision and rollback authority. No team may waive missing reference evidence by declaring an engineering test successful.

**First implementation milestone, if authorized later.** Complete the 13 containment checks, record the pre-change evidence manifest, and establish failing regression cases for R01–R07 in an isolated workspace. Keep full implementation and any operational action outside this planning deliverable.
