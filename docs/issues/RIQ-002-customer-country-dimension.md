# RIQ-002 — Review customer-to-country dimension behavior

**Priority:** Medium  
**Area:** Warehouse dimensional model  
**Status:** Open — design decision required

## Evidence

The pipeline builds `customers` from `customer_id` and `country`, drops duplicate customer IDs, and therefore retains only one country row for each customer. The fact table separately retains country at transaction grain.

## Risk

A customer who transacts from more than one country will have one country selected in `dim_customer`. Customer-level country attribution can be misleading if the dimension is later used as the customer's permanent country.

## Recommended options

- Keep country solely as a transaction-level dimension and do not treat it as a stable customer attribute; or
- Model customer-country history/association explicitly if the business requires it.

## Acceptance criteria

Document the chosen meaning of country and test customers with multiple distinct countries.
