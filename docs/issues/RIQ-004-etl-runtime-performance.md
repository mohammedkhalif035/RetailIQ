# RIQ-004 — Reduce ETL execution time

**Priority:** Medium  
**Area:** Performance  
**Status:** Open — optimize after profiling

## Evidence

The supplied pipeline log records completed runs of approximately 2,200.8 seconds and 2,285 seconds (about 37–38 minutes) in the original environment.

## Risk

Long full-refresh runtimes make iteration and repeat execution expensive.

## Recommended investigation

1. Measure extraction, transformation, each database load, dimension creation, view creation, and Excel export separately.
2. Benchmark PostgreSQL `COPY` or another bulk-load strategy against current Pandas `to_sql` calls.
3. Review chunk sizes and SQLAlchemy insert strategy.
4. Avoid unnecessary copies and repeated full-frame operations where profiling shows a bottleneck.
5. Add database indexes after bulk loading where query performance requires them.

## Acceptance criteria

Publish before/after timings using the same machine, source data, and database configuration.
