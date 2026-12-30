# Methane Shadow Hunter

**Monitoring is paused.** All operational results, historical benchmarks, draft reports, facility matches and alert examples are unsupported. Keep earlier copies private. Do not rely on them for compliance, attribution, safety or performance decisions.

## What still works

From the repository root in a prepared Python environment, run `python -m src.pipeline --demo --no-llm`. This is a disconnected exercise on a local CSV fixture and a separate synthetic plume. It does not produce an independent estimate, identify a source, publish a report, update history or send alerts. An exit code of zero means the exercise ran. The operational status remains unavailable. A live request exits unsuccessfully.

The [frontend](frontend/README.md) displays only an offline notice. The [Django application](server/README.md) denies operational access. Keep both disconnected from shared networks. Do not serve the repository root, an old build or historical materials. Do not run archived utilities, dormant modules, previous releases or reports as operational tools.

## Review record

- [Phase 1 verification and remaining release gates](containment/PHASE1.md)
- [Withdrawn claims](containment/claims.csv)
- [Original audit](audit/REPORT.md) and [remediation plan](audit/REMEDIATION-PLAN.md)

The audit, previous revisions, local documentation and drafts are historical evidence. Earlier instructions and checklists are superseded. Existing audit scripts target the original checkout and may write outputs. Preserve them without rerunning in place. Keep private snapshots, reports, credentials and database exports outside version control and deployment artifacts.
