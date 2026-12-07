# RIQ-008 — Add automated tests for ETL and business rules

**Priority:** Medium  
**Area:** Testing / reliability  
**Status:** Open

## Evidence

No automated unit or integration test files were present in the supplied project archive; the `tests` directory contained only a placeholder.

## Recommended test coverage

- Worksheet detection and extraction schema checks.
- Numeric/date conversion and invalid-value handling.
- Duplicate detection behavior.
- Return/cancellation classification.
- Customer and country dimension key mapping.
- Revenue and order aggregation reconciliation.
- PostgreSQL load idempotency/refresh behavior.

## Acceptance criteria

Tests run from a documented command and cover core transformations plus at least one database integration path.
