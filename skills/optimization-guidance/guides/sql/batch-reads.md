# Remove N+1 queries without multiplying rows

Use this when an application loads related records inside a loop, a serializer makes hidden SQL calls, or a join inflates totals. For multiple consumers, [budget calls by scope and flush boundary](../systems/budget-external-calls.md), including late listeners.

## Choose the result shape first

If 1,000 parent rows trigger 1,000 child lookups, the observable cost is 1,001 statements even with an indexed lookup. If only 120 distinct parent keys are needed and a safe batch holds 50, use one parent query plus three child queries. The count becomes `1 + ceil(distinctKeys / batchSize)`. Include any separate count queries or loading triggered during mapping.

For an existence flag use `EXISTS`. For a total, aggregate before combining independent one-to-many relations.

```sql
WITH totals AS (
    SELECT tenant_id, order_id, SUM(amount) AS amount
    FROM line_items
    WHERE tenant_id = :tenant AND order_id IN (:id1, :id2, :id3)
    GROUP BY tenant_id, order_id
)
SELECT o.id, COALESCE(t.amount, 0) AS amount
FROM orders AS o
LEFT JOIN totals AS t
    ON t.tenant_id = o.tenant_id AND t.order_id = o.id
WHERE o.tenant_id = :tenant AND o.id IN (:id1, :id2, :id3)
ORDER BY o.id;
```

Assume non-null amounts and a required zero for orders without items. Bind one placeholder per key or use a supported array parameter. Skip an empty key set. Never mix security scopes or inconsistent snapshots to fill a batch.

## Keep independent totals independent

Suppose one order has items worth 12, 12, and 7 and payments of 10 and 21. Both totals should be 31. Joining both raw tables to the same order produces six rows and returns 62 for items and 93 for payments. `SUM(DISTINCT amount)` also fails. The two items worth 12 are separate purchases.

Restrict both aggregates to the requested parents. Each must return at most one row per full parent key before the final joins.

```sql
WITH requested AS (
    SELECT tenant_id, id
    FROM orders
    WHERE tenant_id = :tenant AND id IN (:id1, :id2, :id3)
), items AS (
    SELECT l.tenant_id, l.order_id, SUM(l.amount) AS due
    FROM line_items AS l
    JOIN requested AS r ON r.tenant_id = l.tenant_id AND r.id = l.order_id
    GROUP BY l.tenant_id, l.order_id
), paid AS (
    SELECT p.tenant_id, p.order_id, SUM(p.amount) AS received
    FROM payments AS p
    JOIN requested AS r ON r.tenant_id = p.tenant_id AND r.id = p.order_id
    GROUP BY p.tenant_id, p.order_id
)
SELECT r.id, COALESCE(i.due, 0) AS due, COALESCE(p.received, 0) AS received
FROM requested AS r
LEFT JOIN items AS i ON i.tenant_id = r.tenant_id AND i.order_id = r.id
LEFT JOIN paid AS p ON p.tenant_id = r.tenant_id AND p.order_id = r.id
ORDER BY r.id;
```

For one parent with `a` items and `b` payments, two direct left joins produce `max(1,a) × max(1,b)` rows. Separate aggregates consume `a + b` matching child rows and retain one final row per parent. This counts logical rows. Check [the physical plan](inspect-query-plans.md) for repeated scans, materialization, aggregate memory and spills. If line items and payments must match by a finer key, group at that key instead.

## Bound transfer as well as round trips

If a report uses 200 identifiers of 8 bytes each, fetching 200 full records of 4 KiB each moves 819,200 payload bytes instead of 1,600 before protocol overhead. Project the required fields. Push filtering and aggregation to the data owner when comparison, null handling, collation, rounding, permissions and snapshot semantics agree. Check server work and application decoding as well as wire bytes.

A single unbounded join can replace many tiny calls with a much larger transfer. Compare the [chatty I/O](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/chatty-io/) and [extraneous fetching](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/extraneous-fetching/) failure modes.

## Preserve the caller's semantics

- **DO** keep an ordered list of original requests. Map the returned rows by their full key and reconstruct duplicates and missing records according to the contract. SQL `IN` alone cannot do this.
- **DO** page parent keys before expanding large child collections when the limit refers to parents. Limit parameters, result bytes, and time spent collecting a batch.
- **DON'T** join three items to two payments and sum both directly. Six intermediate rows repeat every item twice. Aggregate both relations separately or read them in bounded groups.

**Cost.** Hash-based reconstruction takes expected `O(requests + returned rows)` work. Include retained keys and child rows. A statement count alone cannot establish server CPU, I/O, or peak application memory.

**Verify** duplicate IDs, a missing parent, a parent without children, identical IDs in two tenants, and a parent with an extreme fan-out. Trace executed statements after full serialization. For ORM behavior, check the relevant [Hibernate fetching guidance](https://docs.hibernate.org/orm/7.1/introduction/html_single/).
