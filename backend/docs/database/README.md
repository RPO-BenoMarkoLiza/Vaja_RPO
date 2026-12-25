# Database schema and visual diagrams

These files describe the applied local SQLite schema, not application records.

| File | Purpose |
| --- | --- |
| `schema.dbml` | Eight main store tables and their relationships; start here for the school presentation. |
| `schema-full.dbml` | All 19 application/framework tables, including Django authentication, sessions, admin and migration history. |
| `schema.sql` | Exact SQLite DDL, including checks, foreign keys and indexes; contains no data. |

## Open as a visual diagram

1. Open [dbdiagram.io](https://dbdiagram.io/).
2. Create a diagram and replace the example text in the DBML editor with the
   contents of `schema.dbml` (or `schema-full.dbml` for the whole database).
3. The tool draws the tables and relationships. Arrange the tables as desired;
   its toolbar can export the diagram as PDF or PNG.

See the [official editor guide](https://docs.dbdiagram.io/basic-editing-experience/)
and [DBML syntax documentation](https://dbml.dbdiagram.io/docs/).
The files have been created locally; nothing has been uploaded or published.

## Main relationships

```mermaid
erDiagram
    accounts_user ||--o{ cart_cartitem : has
    accounts_user ||--o{ orders_order : places
    catalog_category ||--o{ catalog_product : contains
    catalog_product ||--o{ cart_cartitem : appears_in
    orders_order ||--o{ orders_orderitem : contains
    orders_order ||--o{ orders_payment : paid_by
    orders_order ||--o{ orders_orderstatusevent : tracked_by
    accounts_user |o--o{ orders_orderstatusevent : records
    catalog_product ||--o{ orders_orderitem : referenced_by
```

`cart_cartitem` stores a user's product and quantity; there is no separate Cart
table. `orders_orderitem` stores the name and price at checkout so later product
edits do not change historical orders. `orders_payment` stores each payment attempt
and refund with the last four card digits only. `orders_orderstatusevent` stores when
an order reached each status and which user changed it. Product and category tables
include the EN/ES/SL translation columns. Language selection itself is stored in a
browser cookie, not a database table.

The focused diagram includes the User fields but omits Django's auxiliary
permission/group/session tables. The full diagram includes them. The internal
SQLite `sqlite_sequence` bookkeeping table is excluded from both diagrams.

DBML is a diagram representation, not a replacement for Django migrations. Some
SQLite details (CHECK constraints, the partial case-insensitive email uniqueness
index, and deferred foreign-key enforcement) are preserved in the SQL export,
not represented by the diagram. SQLite stores price columns as `decimal`; Django
enforces their configured precision. Django's CASCADE/PROTECT behavior runs in
the ORM and should not be inferred from database-level ON DELETE clauses.
Do not run schema.sql against the existing store database; it is for inspecting
the schema or recreating structure in a new, empty SQLite database.

## Refresh exports after model changes

From the backend directory:

```bash
source .venv/bin/activate
python manage.py migrate
python scripts/export_schema.py
```

The exporter uses Python's standard library and opens the source database
read-only. It validates the SQL by recreating the schema in an empty in-memory
database and comparing columns, relationships and schema objects. No user rows,
password hashes, sessions or product records are included.
