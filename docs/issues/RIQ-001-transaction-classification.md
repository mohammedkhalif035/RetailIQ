# RIQ-001 — Validate return and cancellation classification

**Priority:** High  
**Area:** Transformation / business rules  
**Status:** Open — validation required

## Evidence

In `src/pipeline.py`, rows with negative quantity are first labelled `RETURN`, then invoices whose identifiers start with `C` are relabelled `CANCELLATION`. The second assignment takes precedence. The supplied Excel summary records 0 `RETURN` rows and 19,104 `CANCELLATION` rows.

## Risk

If legitimate returns use cancellation-prefixed invoice identifiers, they will not be counted as returns. Return value, net revenue, product return metrics, and customer net revenue may therefore be incomplete or misclassified.

## Recommended investigation

1. Profile negative-quantity rows by invoice prefix and other source attributes.
2. Inspect representative records from each group against the dataset's documented semantics.
3. Agree explicit business definitions for cancellations versus returns.
4. Update classification precedence only after validation.
5. Reconcile row counts and monetary totals before/after the change.

## Acceptance criteria

- Every negative-quantity row is assigned according to a documented rule.
- Cancellation and return counts are independently reconciled to source records.
- Monthly, product, and customer return metrics are checked against a trusted sample.
