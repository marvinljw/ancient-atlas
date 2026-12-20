# Database schema

Source of truth: [`db/schema.sql`](../db/schema.sql). Keep this diagram in sync when the schema changes.

```mermaid
erDiagram
  STYLES ||--o{ BUILDINGS : has
  STYLES ||--o{ STYLE_FEATURES : has
  BUILDINGS ||--o{ BUILDING_IMAGES : has
  BUILDINGS ||--o{ BUILDING_HEIGHTS : has
  BUILDINGS ||--o{ BUILDING_FEATURES : has

  STYLES {
    integer id PK
    text name UK
    text summary
    integer start_year
    integer end_year
    text arches
    text ceilings
    text walls
    text windows
    text weight_carried_by
    text built_for
    text construction
    text history
    text image_url
    text image_caption
    timestamptz created_at
    timestamptz updated_at
  }

  STYLE_FEATURES {
    integer id PK
    integer style_id FK
    text title
    text description
    integer position
  }

  BUILDINGS {
    integer id PK
    integer style_id FK
    text name
    text building_type
    text substyle
    text summary
    text history
    text city
    text country
    integer year_built
    boolean is_year_built_approx
    text_array materials
    text_array architects
    numeric latitude
    numeric longitude
    text wikidata_id UK
    text wikipedia_url
    timestamptz created_at
    timestamptz updated_at
  }

  BUILDING_IMAGES {
    integer id PK
    integer building_id FK
    text url
    text caption
    text author
    text licence
    integer position
  }

  BUILDING_HEIGHTS {
    integer id PK
    integer building_id FK
    numeric height "metres"
    text part "tower, spire"
    date end_date
  }

  BUILDING_FEATURES {
    integer id PK
    integer building_id FK
    text title
    text description
    text image_url
    text source "wikidata or ai"
    text wikidata_id
  }
```

## Notes

- **PK** primary key · **FK** foreign key · **UK** unique
- `text_array` = Postgres `text[]` (a list of strings)
- `year_built`, `start_year`, `end_year`: negative = BC
- `is_year_built_approx`: true when Wikidata marks the date as circa, a range, or less precise than a year; the page shows "c. 128"
- `building_heights`: Wikidata can list several heights per building (towers, spire)
- `building_features`: from Wikidata parts (P527) when available, otherwise AI-drafted (`source = 'ai'`)
