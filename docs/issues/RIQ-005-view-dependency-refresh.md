# RIQ-005 — Make warehouse refresh and mart-view dependencies safer

**Priority:** Medium  
**Area:** PostgreSQL object lifecycle  
**Status:** Partially mitigated; hardening remains

## Evidence

The supplied log contains a failed run in which PostgreSQL refused to drop `warehouse.dim_product` because `mart.vw_product_performance` depended on it. The current pipeline explicitly drops four mart views before replacing warehouse tables and recreates them afterward.

## Risk

Dropping reporting views during a refresh creates a period when reporting objects are unavailable. A failure between dropping and recreating them can leave the mart incomplete. The current approach also relies on a manually maintained list of dependent views.

## Recommended improvement

Use stable table definitions and transactional/staging swaps where possible. Manage view dependencies centrally and ensure a failed refresh leaves the previous published model usable.

## Acceptance criteria

A deliberately interrupted refresh does not leave the reporting layer permanently missing or inconsistent.
