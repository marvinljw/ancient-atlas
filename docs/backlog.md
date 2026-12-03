# Backlog

Ideas parked for later. Pick them up when the related feature is being built.

## When building the importer

### 1. Import log (`import_runs`)

One row per importer run. Answers "did the last import work?" and feeds monitoring/alerts in Phase 5.

```sql
CREATE TABLE import_runs (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    started_at  timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,                 -- NULL while still running
    status      text NOT NULL DEFAULT 'running',
    added       integer NOT NULL DEFAULT 0,
    updated     integer NOT NULL DEFAULT 0,
    error       text,                        -- message if it failed

    CHECK (status IN ('running', 'success', 'failed'))
);
```

| id | started_at | finished_at | status | added | updated | error |
|---|---|---|---|---|---|---|
| 1 | 09:00 | 09:02 | success | 30 | 0 | |
| 2 | 10:00 | 10:00 | failed | 0 | 0 | Wikidata timeout |

### 2. Audit log (`audit_log`)

One row for every change to a row, written automatically by a trigger. Answers "what exactly changed, and when?". More complex and grows quickly, so it's a good separate learning exercise.

```sql
CREATE TABLE audit_log (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    table_name text NOT NULL,
    row_id     integer NOT NULL,
    action     text NOT NULL,                -- INSERT / UPDATE / DELETE
    old_data   jsonb,                        -- row before the change
    new_data   jsonb,                        -- row after the change
    changed_at timestamptz NOT NULL DEFAULT now()
);
-- Plus a trigger function on buildings (and others) that inserts a row here
-- on every INSERT, UPDATE or DELETE.
```

| table_name | row_id | action | old_data | new_data | changed_at |
|---|---|---|---|---|---|
| buildings | 7 | UPDATE | `{"year_built": 1160}` | `{"year_built": 1163}` | 10:00 |

## Maybe later

- `created_at` on child tables (`building_images`, `building_heights`, `building_features`, `style_features`), only if an audit trail per photo/feature is ever needed:
  `ALTER TABLE building_images ADD COLUMN created_at timestamptz NOT NULL DEFAULT now();`
- `architects` + `building_architects` tables (many-to-many) if architect pages are ever wanted. Today `buildings.architects` is a simple `text[]` list.
