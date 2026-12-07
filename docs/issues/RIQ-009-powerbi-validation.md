# RIQ-009 — Validate Power BI model, relationships, and KPI totals

**Priority:** Medium  
**Area:** BI / semantic model  
**Status:** Open — validation required

## Evidence

The supplied project includes a PBIX file and DAX measure definitions. The supplied materials do not provide automated evidence that all model relationships, report visuals, filter interactions, and KPI totals have been reconciled against SQL outputs.

## Risk

A dashboard can look correct while totals are duplicated, filter context is incorrect, or a measure aggregates at an unintended grain. For example, distinct monthly counts should not be summed to produce period-wide distinct counts.

## Recommended validation

1. Document the Power BI table relationships and cardinalities.
2. Compare key KPI values with SQL queries for the same date/filter context.
3. Test slicers and cross-filter interactions.
4. Check order and customer measures for distinct-count semantics.
5. Capture a reconciliation checklist with expected values.

## Acceptance criteria

A documented set of KPI reconciliation results and verified model relationships is available.
