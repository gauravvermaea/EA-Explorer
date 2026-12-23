-- =====================================================================================
-- 0153_tradeoffs: architecture trade-offs in a project (D1263; owner, 22 Dec 2026: "add for each project a trade off
--   screen for helping come to architecture tradeoff. A project can have one or more trade offs for various
--   architecture alternates"). No version change.
--   * proj.tradeoffs: one per architecture question (TO-001...): the question, what is traded off, the ADM phase, what
--     it answers, its criteria and options (each option's pros, cons, scores, links, whether it is selected and for
--     which criteria), why, consequences and notes; its decision record in the Governance log once sent for sign-off.
--   * proj.tradeoff_events: what was done to it, by whom and when.
--   Tables only: every rule and figure is in eax/tradeoffs.py (D248).
-- =====================================================================================

CREATE TABLE IF NOT EXISTS proj.tradeoffs (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guid         uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    project_id   bigint NOT NULL REFERENCES proj.projects (id) ON DELETE CASCADE,
    ref          text NOT NULL,                       -- TO-001, in its project
    question     text NOT NULL,
    traded_off   text NOT NULL DEFAULT '',
    phase        text NOT NULL DEFAULT '',            -- an ADM phase, as the Governance log names them
    answers      jsonb NOT NULL DEFAULT '[]',         -- [{kind: question | ask, ref, label}]
    criteria     jsonb NOT NULL DEFAULT '[]',         -- [{id, name, description, weight, sources}]
    options      jsonb NOT NULL DEFAULT '[]',         -- [{id, letter, name, ..., scores, links, selected, part, taken_for}]
    why          text NOT NULL DEFAULT '',
    consequences text NOT NULL DEFAULT '',
    notes        text NOT NULL DEFAULT '',
    record_guid  uuid,                                -- its Architecture Decision Record in proj.gov_records
    created_by   text NOT NULL,
    created_at   timestamptz NOT NULL DEFAULT now(),
    changed_by   text NOT NULL DEFAULT '',
    changed_at   timestamptz,
    UNIQUE (project_id, ref)
);
CREATE INDEX IF NOT EXISTS tradeoffs_project ON proj.tradeoffs (project_id);

CREATE TABLE IF NOT EXISTS proj.tradeoff_events (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tradeoff_id  bigint NOT NULL REFERENCES proj.tradeoffs (id) ON DELETE CASCADE,
    by_user      text NOT NULL,
    action       text NOT NULL,
    note         text NOT NULL DEFAULT '',
    at           timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS tradeoff_events_tradeoff ON proj.tradeoff_events (tradeoff_id, at DESC);

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'eax_migrator') THEN
        GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA proj TO eax_migrator;
        GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA proj TO eax_migrator;
    END IF;
END;
$$;
