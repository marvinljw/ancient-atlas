-- Ancient Atlas database schema (PostgreSQL 16)
-- Postgres runs this automatically on first start (files in
-- /docker-entrypoint-initdb.d run in alphabetical order: schema.sql, then seed.sql).


-- Extensions for building search (both ship with Postgres).
--   unaccent: strips accents, so "carree" can find "Maison Carrée"
--   pg_trgm:  trigram indexes, so LIKE '%carree%' can use an index
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS pg_trgm;


-- Lowercase and strip accents: fold('Maison Carrée') = 'maison carree'.
-- Same idea as fold() in api/utils/text.py. Wrapped in our own function
-- because a generated column only accepts IMMUTABLE functions, and
-- unaccent() isn't marked as one.
CREATE FUNCTION fold(text) RETURNS text AS $$
    SELECT lower(public.unaccent('public.unaccent', $1))
$$ LANGUAGE sql IMMUTABLE;


-- Keeps updated_at current: runs before every UPDATE on tables that use it.
CREATE FUNCTION set_updated_at() RETURNS trigger AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;


-- ---------------------------------------------------------------------------
-- styles: one row per architectural style (roman, romanesque, gothic)
-- Written by hand in seed.sql, not imported.
-- ---------------------------------------------------------------------------
CREATE TABLE styles (
    id                integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name              text NOT NULL UNIQUE,          -- 'gothic' (lowercase, used in URLs and filters)
    summary           text NOT NULL,                 -- one-line description
    start_year        integer NOT NULL,              -- negative = BC
    end_year          integer NOT NULL,
    arches            text NOT NULL,                 -- comparison table on the styles page
    ceilings          text NOT NULL,
    walls             text NOT NULL,
    windows           text NOT NULL,
    weight_carried_by text NOT NULL,
    built_for         text NOT NULL,
    construction      text NOT NULL,                 -- how it was built
    history           text NOT NULL,
    image_url         text,
    image_caption     text,
    created_at        timestamptz NOT NULL DEFAULT now(),
    updated_at        timestamptz NOT NULL DEFAULT now(),

    CHECK (name = lower(name)),
    CHECK (start_year <> 0 AND end_year <> 0),        -- no year 0: 1 BC is followed by AD 1
    CHECK (end_year >= start_year)
);

CREATE TRIGGER styles_updated_at
    BEFORE UPDATE ON styles
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();


-- Key features of a style ("Pointed arches", "Rib vaults", ...)
CREATE TABLE style_features (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    style_id    integer NOT NULL REFERENCES styles (id) ON DELETE CASCADE,
    title       text NOT NULL,
    description text NOT NULL,
    position    integer NOT NULL,                    -- display order, 0 first

    CHECK (position >= 0),
    UNIQUE (style_id, position)
);


-- ---------------------------------------------------------------------------
-- buildings: filled by seed.sql and later by the importer (via the API)
-- ---------------------------------------------------------------------------
CREATE TABLE buildings (
    id            integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    style_id      integer NOT NULL REFERENCES styles (id),  -- can't delete a style that still has buildings
    name          text NOT NULL,                     -- shown on pages: 'Maison Carrée'
    search_name   text GENERATED ALWAYS AS (fold(name)) STORED,  -- search only: 'maison carree'; Postgres keeps it in sync
    building_type text,                              -- 'cathedral', 'amphitheatre', ...
    substyle      text,                              -- 'French Gothic'
    summary       text,                              -- one-line intro
    history       text,                              -- the "About" section
    city          text NOT NULL,
    country       text NOT NULL,
    year_built    integer NOT NULL,                  -- negative = BC
    is_year_built_approx boolean NOT NULL DEFAULT false, -- true = date only roughly known, shown as "c. 128"
    materials     text[] NOT NULL DEFAULT '{}',      -- {'limestone'}
    architects    text[] NOT NULL DEFAULT '{}',      -- {'Jean de Chelles', 'Pierre de Montreuil'}
    latitude      numeric(9, 6) NOT NULL,
    longitude     numeric(9, 6) NOT NULL,
    wikidata_id   text UNIQUE,                       -- 'Q2981'; lets the importer update, not duplicate
    wikipedia_url text,
    created_at    timestamptz NOT NULL DEFAULT now(),
    updated_at    timestamptz NOT NULL DEFAULT now(),

    CHECK (year_built <> 0),                          -- no year 0: 1 BC is followed by AD 1
    CHECK (latitude  BETWEEN -90  AND 90),
    CHECK (longitude BETWEEN -180 AND 180),
    CHECK (wikidata_id ~ '^Q[0-9]+$')
);

CREATE TRIGGER buildings_updated_at
    BEFORE UPDATE ON buildings
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- Indexes for the filters on the browse page (style, country, century).
-- Postgres indexes primary keys and UNIQUE columns automatically, but not foreign keys.
CREATE INDEX buildings_style_id_idx   ON buildings (style_id);
CREATE INDEX buildings_country_idx    ON buildings (country);
CREATE INDEX buildings_year_built_idx ON buildings (year_built);

-- Name search: WHERE search_name LIKE '%' || fold(:query) || '%'
-- A normal index can't help with a leading '%'; a trigram (GIN) index can.
CREATE INDEX buildings_search_name_idx ON buildings USING gin (search_name gin_trgm_ops);


-- Photos of a building. position 0 = hero photo (detail page and browse card).
CREATE TABLE building_images (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    building_id integer NOT NULL REFERENCES buildings (id) ON DELETE CASCADE,
    url         text NOT NULL,                       -- Wikimedia Commons link, never the file itself
    caption     text,
    author      text,
    licence     text,
    position    integer NOT NULL,

    CHECK (position >= 0),                            -- 0 = hero photo, nothing sorts before it
    UNIQUE (building_id, position)
);


-- Heights of a building. Wikidata can list several (towers 69 m, spire 90 m).
CREATE TABLE building_heights (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    building_id integer NOT NULL REFERENCES buildings (id) ON DELETE CASCADE,
    height      numeric(6, 2) NOT NULL,              -- in metres
    part        text,                                -- 'tower', 'spire'; NULL = whole building
    end_date    date,                                -- when it stopped being true (spire burned 2019-04-15)

    CHECK (height > 0)
);

CREATE INDEX building_heights_building_id_idx ON building_heights (building_id);


-- Key features of a building ("South rose window", "Flying buttresses", ...)
-- Filled from Wikidata parts (P527) when the building has them;
-- otherwise AI-drafted features are added instead.
CREATE TABLE building_features (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    building_id integer NOT NULL REFERENCES buildings (id) ON DELETE CASCADE,
    title       text NOT NULL,
    description text,                                -- Wikidata's short description can be empty
    image_url   text,
    source      text NOT NULL,                       -- 'wikidata' or 'ai' (page shows an "AI-written" label for 'ai')
    wikidata_id text,                                -- the part's own item, e.g. 'Q63170328' (spire)

    CHECK (source IN ('wikidata', 'ai')),
    CHECK (source <> 'wikidata' OR wikidata_id IS NOT NULL),   -- Wikidata rows must say which item they came from
    CHECK (wikidata_id ~ '^Q[0-9]+$'),
    UNIQUE (building_id, wikidata_id)                -- lets the importer update a part instead of duplicating it
);
