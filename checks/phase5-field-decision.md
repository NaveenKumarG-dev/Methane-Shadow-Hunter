# Phase 5 disposition • 2027-01-01

The project owner confirmed that no approved protocol, independent measurements or capability-specific review decisions are available and directed that field claims remain disabled. The code-only review is complete. No field study was opened, no threshold was approved and no independent signature was supplied. The R07 historical waiver does not extend to scientific claims.

| Capability | Decision | Evidence needed to reconsider |
|---|---|---|
| XCH4 detection and geographic transfer | Disabled | Predeclared targets and a sampled, independently adjudicated set of opportunities, including negatives and missed events across regions and later seasons |
| Provider-rate field performance | Disabled | Qualified provider records, matched independent reference releases and approved error limits |
| Independent flux estimation | Disabled | Measured enhancements, a validated instrument operator, event-specific transport evidence and separate flux validation |
| Interval calibration | Disabled | Independent event-level coverage, width and availability by intended stratum against predeclared limits |
| Named source attribution | Disabled | Reviewed inventory, surveyed sources, blind adjudication and signed harm and coverage limits |

## Offline checks

[Holdout preflight and diagnostics](phase5_holdout.py) check metadata separation and report unweighted descriptive metrics for one method and stratum at a time. They do not authenticate protocols or study inputs, calculate sampling-adjusted bounds, or grant release. Use distinct season-period and event identifiers. Distance checks use point locations. Independently review any overlapping footprints before using field data.

[Six regression tests](test_phase5_holdout.py) cover shared identifiers, spatial and temporal leakage, late freezes, repeated events, absent intervals, missed opportunities, unknown sources and unverified predictions. All-abstention results leave conditional risk undefined.

At revision 9ac9d9a, the offline runner passed 14 unit, 31 scientific, 22 contract and 20 SQLite checks. The disposable MySQL rehearsal passed 20 tests and restored 18 matching records in 2.12 seconds. Two frontend tests passed. The original 146 archived files and nine local table exports matched. SQLite reproduced all 1,862 quarantined rows with zero eligible rows.

The [original Phase 5 record](phase5-offline-2027-01-01.md) retains the numerical replay and sensitivity results. All field evidence requirements in [the plan](../audit/REMEDIATION-PLAN.md#validation) remain in force. Deployment stays deferred.
