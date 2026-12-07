# Known Issues Register — RetailIQ v1

These are open findings from code and supplied execution/report artifacts. They are documented separately; v1 does not claim they are fixed.

| ID | Priority | Area | Summary | Status |
|---|---|---|---|---|
| [RIQ-001](issues/RIQ-001-transaction-classification.md) | High | Business logic | Cancellation rule overrides negative-quantity return rule; report shows zero RETURN rows | Open — validate |
| [RIQ-002](issues/RIQ-002-customer-country-dimension.md) | Medium | Data model | Customer dimension keeps one country per customer | Open — design decision |
| [RIQ-003](issues/RIQ-003-full-refresh-loading.md) | Medium | ETL | Tables are replaced on every run; no incremental load | Known limitation |
| [RIQ-004](issues/RIQ-004-etl-runtime-performance.md) | Medium | Performance | Supplied run log records approximately 2,200–2,285 seconds | Open — optimize |
| [RIQ-005](issues/RIQ-005-view-dependency-refresh.md) | Medium | Database operations | Prior run failed on dependent views; explicit view drops were added, but refresh remains destructive/brittle | Partially mitigated |
| [RIQ-006](issues/RIQ-006-secrets-and-config.md) | High | Security | Local `.env` exists in source archive; it must never be committed | Mitigated in v1 packaging; verify credentials/rotation |
| [RIQ-007](issues/RIQ-007-validation-policy.md) | Medium | Data quality | Required-field policy and duplicate key definition need documented business approval | Open — validate |
| [RIQ-008](issues/RIQ-008-automated-tests.md) | Medium | Testing | No automated test suite is present | Open — add tests |
| [RIQ-009](issues/RIQ-009-powerbi-validation.md) | Medium | BI | PBIX and DAX assets are included, but full model/visual/KPI reconciliation is not evidenced by automated checks | Open — validate |

## Release handling

- Do not silently change source business logic to close an issue.
- Reproduce and validate each issue against the original dataset and business definitions.
- Close issues only after code changes and a repeatable validation result are available.
