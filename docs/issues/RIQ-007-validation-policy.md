# RIQ-007 — Formalize data validation and duplicate rules

**Priority:** Medium  
**Area:** Data quality  
**Status:** Open — business validation required

## Evidence

The pipeline rejects missing invoice, stock code, invalid date, missing quantity, missing price, non-positive price, zero quantity, and duplicate rows based on a selected subset of columns. Description and Country are not part of the invalid mask; they receive fallback values later (`Unknown product` / `Unknown`).

## Risk

The phrase “required fields” may be interpreted differently by business users. Duplicate detection also omits Description and source sheet from the comparison subset, which may or may not match the intended transaction-line identity.

## Recommended investigation

- Document mandatory versus optional source attributes.
- Validate the duplicate key with domain knowledge.
- Retain rejected reasons and report counts by reason.
- Add representative test cases for missing values, duplicates, zero quantity, negative quantity, and invalid prices.

## Acceptance criteria

A documented validation contract and tests cover each rule and its edge cases.
