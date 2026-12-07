# RIQ-003 — Replace full-refresh loading with a controlled load strategy

**Priority:** Medium  
**Area:** ETL / database loading  
**Status:** Known limitation

## Evidence

`src/pipeline.py` uses Pandas `to_sql(..., if_exists="replace")` for raw, staging, and warehouse tables.

## Risk

Each run drops and recreates tables, which can remove indexes, constraints, grants, and dependencies unless they are recreated. It also reloads all source records even when only a small increment is new.

## Recommended improvement

For a future version, load into staging tables, validate the batch, then perform transactional inserts/upserts using stable business keys or source identifiers. Preserve schema objects and define a repeatable rollback strategy.

## Acceptance criteria

- Re-running the same batch does not duplicate records.
- A new batch only processes new/changed records where incremental behavior is required.
- Constraints, indexes, grants, and reporting dependencies remain intact.
