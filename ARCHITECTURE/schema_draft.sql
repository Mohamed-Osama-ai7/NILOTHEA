-- DRAFT for review. Not applied to any database.
-- PostgreSQL 15+ with pgvector and PostGIS. Explained in data_model.md.

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TYPE entity_kind AS ENUM ('physical_object','replica','digital_surrogate','person','place','institution','period');
CREATE TYPE epistemic_status AS ENUM ('SUPPORTED','INTERPRETATION','UNKNOWN','REJECTED','SUPERSEDED');
CREATE TYPE certainty AS ENUM ('PROBABLE','POSSIBLE');
CREATE TYPE stance AS ENUM ('supports','contradicts','silent');
CREATE TYPE review_state AS ENUM ('DRAFT','REVIEWED');
CREATE TYPE text_method AS ENUM ('human','machine','machine_edited');
CREATE TYPE source_access AS ENUM ('opened','excerpt');
CREATE TYPE match_decision AS ENUM ('PENDING','SAME','DIFFERENT');
CREATE TYPE answer_type AS ENUM ('person','place','date','size','material','identity','purpose','content','relation');
CREATE TYPE relation_class AS ENUM ('identity','component','replica','representation','association');
CREATE TYPE rights_status AS ENUM ('OPEN_CC0','OPEN_CC_BY','OPEN_CC_BY_SA','PUBLIC_DOMAIN_MARK','VIEW_ONLY',
  'RESEARCH_ONLY','NON_COMMERCIAL','PERMISSION_REQUIRED','UNKNOWN','REVOKED');

-- Languages and text search ------------------------------------------------------------------

CREATE TABLE language (
  code       text PRIMARY KEY,
  direction  text NOT NULL CHECK (direction IN ('ltr','rtl'))
);

CREATE FUNCTION normalize_text(t text) RETURNS text LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$
  -- Unify Arabic letter variants, then drop vowel signs and the stretching character.
  SELECT regexp_replace(translate(lower(t), 'أإآٱىة', 'اااايه'), '[\u064B-\u065F\u0670\u0640]', '', 'g')
$$;

CREATE FUNCTION text_vector(lang text, t text) RETURNS tsvector LANGUAGE sql IMMUTABLE PARALLEL SAFE AS $$
  SELECT CASE lang
    WHEN 'ar' THEN to_tsvector('pg_catalog.arabic'::regconfig,  public.normalize_text(t))
    WHEN 'de' THEN to_tsvector('pg_catalog.german'::regconfig,  public.normalize_text(t))
    WHEN 'en' THEN to_tsvector('pg_catalog.english'::regconfig, public.normalize_text(t))
    ELSE           to_tsvector('pg_catalog.simple'::regconfig,  public.normalize_text(t)) END
$$;

-- Entities -----------------------------------------------------------------------------------

CREATE TABLE entity (
  id    text PRIMARY KEY CHECK (id ~ '^ent_[a-z0-9_]+$'),
  kind  entity_kind NOT NULL
);

CREATE TABLE entity_name (
  entity_id     text NOT NULL REFERENCES entity,
  lang          text NOT NULL REFERENCES language,
  name          text NOT NULL,
  is_preferred  boolean NOT NULL DEFAULT false,
  PRIMARY KEY (entity_id, lang, name)
);
CREATE UNIQUE INDEX one_preferred_name ON entity_name (entity_id, lang) WHERE is_preferred;

CREATE TABLE entity_identifier (
  scheme     text NOT NULL,            -- cairo_je, isac, wikidata, pleiades
  value      text NOT NULL,            -- exactly as the institution writes it
  lookup     text GENERATED ALWAYS AS (upper(regexp_replace(value, '[\s.-]', '', 'g'))) STORED,
  entity_id  text NOT NULL REFERENCES entity,
  PRIMARY KEY (scheme, lookup)         -- one accession number can never belong to two records
);
CREATE INDEX identifier_lookup ON entity_identifier (lookup);

CREATE TABLE place (
  entity_id        text PRIMARY KEY REFERENCES entity,
  location         geography(Point, 4326) NOT NULL,
  location_public  boolean NOT NULL DEFAULT false   -- vulnerable sites stay hidden unless released
);

-- Sources and rights -------------------------------------------------------------------------

CREATE TABLE source (
  id           text PRIMARY KEY CHECK (id ~ '^src_[a-z0-9_]+$'),
  title        text NOT NULL,
  institution  text NOT NULL,
  languages    text[] NOT NULL CHECK (cardinality(languages) > 0)
);

CREATE TABLE source_asset (               -- text, photo and model of one source have separate rights
  id             text PRIMARY KEY CHECK (id ~ '^ast_[a-z0-9_]+$'),
  source_id      text NOT NULL REFERENCES source,
  content_class  text NOT NULL CHECK (content_class IN ('text','translation','metadata','image','model_3d','dataset')),
  url            text NOT NULL CHECK (url ~ '^https://'),
  access         source_access NOT NULL,
  checked_on     date NOT NULL
);

CREATE TABLE rights_decision (            -- append-only; the newest row counts
  id                bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  asset_id          text NOT NULL REFERENCES source_asset,
  status            rights_status NOT NULL,
  may_cite          boolean NOT NULL,
  may_display       boolean NOT NULL,
  may_redistribute  boolean NOT NULL,
  may_train         boolean NOT NULL,
  attribution       text NOT NULL,
  basis             text NOT NULL,        -- where the licence or refusal was read
  decided_by        text NOT NULL,
  decided_on        date NOT NULL,
  CHECK (status NOT IN ('UNKNOWN','REVOKED') OR NOT (may_cite OR may_display OR may_redistribute OR may_train)),
  CHECK (status <> 'PERMISSION_REQUIRED' OR NOT (may_display OR may_redistribute OR may_train))
);

CREATE VIEW current_rights AS
  SELECT DISTINCT ON (asset_id) * FROM rights_decision ORDER BY asset_id, id DESC;

-- Claims: every fact and every relation ------------------------------------------------------

CREATE TABLE predicate (
  id            text PRIMARY KEY,
  answer_type   answer_type NOT NULL,     -- who, where, when, how big
  takes_entity  boolean NOT NULL,         -- true: a relation; false: a value
  single_value  boolean NOT NULL,         -- true: two different values mean the sources disagree
  relation      relation_class,           -- what kind of link; only for relations
  cidoc         text NOT NULL,
  UNIQUE (id, takes_entity),
  CHECK (takes_entity = (relation IS NOT NULL))
);

CREATE TABLE claim (
  id             text PRIMARY KEY CHECK (id ~ '^clm_[a-z0-9_]+$'),
  subject_id     text NOT NULL REFERENCES entity,
  predicate_id   text NOT NULL,
  takes_entity   boolean NOT NULL,
  object_id      text REFERENCES entity,
  value_raw      text,                    -- exactly as the source gives it
  value_order    text,                    -- measurement order: 'H', 'L x W x H', or 'not stated'
  value_norm     jsonb,                   -- parsed copy, e.g. {"key": "granodiorite"}; never replaces value_raw
  scope          text NOT NULL DEFAULT 'whole',   -- what was measured: statue, base, whole
  status         epistemic_status NOT NULL,
  certainty      certainty,
  supersedes_id  text REFERENCES claim,
  FOREIGN KEY (predicate_id, takes_entity) REFERENCES predicate (id, takes_entity),
  CHECK (CASE WHEN status = 'UNKNOWN' THEN object_id IS NULL AND value_raw IS NULL
              WHEN takes_entity       THEN object_id IS NOT NULL AND value_raw IS NULL
              ELSE                         object_id IS NULL AND value_raw IS NOT NULL END),
  CHECK (certainty IS NULL OR status = 'INTERPRETATION'),
  CHECK (subject_id <> object_id)
);
CREATE INDEX claim_subject ON claim (subject_id, predicate_id);
CREATE INDEX claim_object ON claim (object_id) WHERE object_id IS NOT NULL;

CREATE TABLE claim_evidence (
  claim_id  text NOT NULL REFERENCES claim,
  asset_id  text NOT NULL REFERENCES source_asset,
  locator   text NOT NULL CHECK (length(locator) >= 3),
  stance    stance NOT NULL,
  PRIMARY KEY (claim_id, asset_id, locator)
);

CREATE TABLE claim_text (                 -- the sentence a visitor reads
  claim_id      text NOT NULL REFERENCES claim,
  lang          text NOT NULL REFERENCES language,
  body          text NOT NULL,
  method        text_method NOT NULL,
  review        review_state NOT NULL DEFAULT 'DRAFT',
  reviewed_by   text,
  reviewed_on   date,
  search        tsvector GENERATED ALWAYS AS (text_vector(lang, body)) STORED,
  PRIMARY KEY (claim_id, lang),
  CHECK ((review = 'REVIEWED') = (reviewed_by IS NOT NULL AND reviewed_on IS NOT NULL))
);
CREATE INDEX claim_text_search ON claim_text USING gin (search);

-- What the public may see --------------------------------------------------------------------
-- The API account can read these views and nothing else. Missing rights mean "not shown".

CREATE VIEW public_evidence AS
  SELECT e.*, a.url, s.title, s.institution, r.attribution
  FROM claim_evidence e
  JOIN source_asset a   ON a.id = e.asset_id
  JOIN source s         ON s.id = a.source_id
  JOIN current_rights r ON r.asset_id = e.asset_id
  WHERE a.access = 'opened' AND r.may_cite;

CREATE VIEW public_claim AS
  SELECT c.* FROM claim c
  WHERE c.status <> 'SUPERSEDED'
    AND EXISTS (SELECT 1 FROM public_evidence e WHERE e.claim_id = c.id
                AND (c.status IN ('UNKNOWN','REJECTED') OR e.stance = 'supports'));

CREATE VIEW public_claim_text AS
  SELECT t.claim_id, t.lang, t.body, t.method, t.review, t.search
  FROM claim_text t JOIN public_claim c ON c.id = t.claim_id;

CREATE VIEW public_place AS
  SELECT entity_id, location FROM place WHERE location_public;

-- "Disputed" is computed, so nobody can forget to mark it.
CREATE VIEW disputed_property AS
  SELECT subject_id, predicate_id, scope, array_agg(DISTINCT v) AS values_found
  FROM (SELECT c.*, coalesce(c.object_id, c.value_norm->>'key', lower(c.value_raw)) AS v
        FROM public_claim c JOIN predicate p ON p.id = c.predicate_id
        WHERE p.single_value AND c.status IN ('SUPPORTED','INTERPRETATION')) x
  GROUP BY 1, 2, 3
  HAVING count(DISTINCT v) > 1;

-- Matching records ---------------------------------------------------------------------------

CREATE TABLE entity_match (               -- decisions are recorded; records are never merged
  a_id        text NOT NULL REFERENCES entity,
  b_id        text NOT NULL REFERENCES entity,
  signals     jsonb NOT NULL,
  decision    match_decision NOT NULL DEFAULT 'PENDING',
  reason      text,
  decided_by  text,
  PRIMARY KEY (a_id, b_id),
  CHECK (a_id < b_id),
  CHECK (decision = 'PENDING' OR (reason IS NOT NULL AND decided_by IS NOT NULL))
);

-- 3D models ----------------------------------------------------------------------------------

CREATE TABLE digital_surrogate (
  entity_id       text PRIMARY KEY REFERENCES entity,
  depicts_id      text NOT NULL REFERENCES entity,
  asset_id        text NOT NULL REFERENCES source_asset,
  creator         text NOT NULL,
  published_on    date,
  capture_method  text,                   -- null means the source does not say
  face_count      integer,
  changes_made    text NOT NULL,          -- CC BY requires stating changes; 'none' if untouched
  CHECK (entity_id <> depicts_id)
);

CREATE VIEW public_model AS
  SELECT d.*, a.url, r.status AS rights, r.attribution
  FROM digital_surrogate d
  JOIN source_asset a   ON a.id = d.asset_id
  JOIN current_rights r ON r.asset_id = d.asset_id
  WHERE a.access = 'opened' AND r.may_display;

-- Search models, traces and history -----------------------------------------------------------

CREATE TABLE model_version (
  id          text PRIMARY KEY,
  task        text NOT NULL,
  revision    text NOT NULL,
  licence     text NOT NULL,
  dimensions  integer
);

CREATE TABLE claim_embedding (
  claim_id   text NOT NULL,
  lang       text NOT NULL,
  model_id   text NOT NULL REFERENCES model_version,
  embedding  vector(384) NOT NULL,
  PRIMARY KEY (claim_id, lang, model_id),
  FOREIGN KEY (claim_id, lang) REFERENCES claim_text ON DELETE CASCADE
);

CREATE TABLE query_trace (                -- the question itself is not stored
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  asked_at       timestamptz NOT NULL DEFAULT now(),
  question_lang  text NOT NULL,
  answer_lang    text NOT NULL,
  answer_type    answer_type,
  outcome        text NOT NULL CHECK (outcome IN ('answered','not_established','needs_choice','declined')),
  claim_ids      text[] NOT NULL,
  data_version   text NOT NULL,
  latency_ms     integer NOT NULL
);

CREATE TABLE audit_event (
  id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  at       timestamptz NOT NULL DEFAULT now(),
  actor    text NOT NULL,
  action   text NOT NULL,
  item     text NOT NULL,
  detail   jsonb NOT NULL DEFAULT '{}'
);

CREATE FUNCTION refuse_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION '% is append-only', TG_TABLE_NAME; END $$;
CREATE TRIGGER rights_append_only BEFORE UPDATE OR DELETE ON rights_decision FOR EACH ROW EXECUTE FUNCTION refuse_change();
CREATE TRIGGER audit_append_only  BEFORE UPDATE OR DELETE ON audit_event     FOR EACH ROW EXECUTE FUNCTION refuse_change();

-- The API account ----------------------------------------------------------------------------

CREATE ROLE nilothea_api NOLOGIN;
GRANT SELECT ON language, entity, entity_name, entity_identifier, predicate, model_version,
  public_evidence, public_claim, public_claim_text, public_place, public_model, disputed_property TO nilothea_api;
GRANT INSERT ON query_trace TO nilothea_api;
