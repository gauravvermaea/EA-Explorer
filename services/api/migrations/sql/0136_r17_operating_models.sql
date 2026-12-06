-- =====================================================================================
-- 0136_r17_operating_models: operating models in a project (the owner, 6 Dec 2026: "should we add operating model
--   to our projects?", the look agreed on the canvas the same day, "Please build it I assume people will be able to
--   add more of the elements as they see fit in each area"). Beside the Business Model Canvas and the customer
--   journeys, in tables of their own in the projects schema, as they have.
--   An operating model has states: the current state, any number of transitions, the target state. Each state holds
--   its areas as one jsonb document (value promise, inputs and triggers, process lanes with their steps, the side
--   path, outputs, feedback, teams, governance forums and their cadence, escalation, the fast track, measures, risks
--   and controls, suppliers, locations, information and systems), every item with an id kept in each copy, so two
--   states compare item by item. Templates are the organisation's (no project). Every change is kept.
--   Tables only; the rules are in eax/operating_models.py (D248).
-- =====================================================================================

CREATE TABLE IF NOT EXISTS proj.operating_models (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guid        uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    project_id  bigint NOT NULL REFERENCES proj.projects (id) ON DELETE CASCADE,
    name        text NOT NULL,
    description text NOT NULL DEFAULT '',
    status      text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'agreed')),
    created_by  text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    changed_by  text NOT NULL DEFAULT '',
    changed_at  timestamptz
);
CREATE INDEX IF NOT EXISTS operating_models_project ON proj.operating_models (project_id);

CREATE TABLE IF NOT EXISTS proj.operating_model_states (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guid        uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    model_id    bigint NOT NULL REFERENCES proj.operating_models (id) ON DELETE CASCADE,
    kind        text NOT NULL DEFAULT 'current' CHECK (kind IN ('current', 'transition', 'target')),
    name        text NOT NULL,
    sort_order  integer NOT NULL DEFAULT 0,
    content     jsonb NOT NULL DEFAULT '{}'::jsonb,      -- the areas, each a list of items with ids kept across copies
    changed_by  text NOT NULL DEFAULT '',
    changed_at  timestamptz
);
CREATE INDEX IF NOT EXISTS operating_model_states_model ON proj.operating_model_states (model_id, sort_order);

CREATE TABLE IF NOT EXISTS proj.operating_model_events (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model_id    bigint NOT NULL REFERENCES proj.operating_models (id) ON DELETE CASCADE,
    action      text NOT NULL,
    username    text NOT NULL,
    at          timestamptz NOT NULL DEFAULT now(),
    note        text NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS operating_model_events_model ON proj.operating_model_events (model_id, at);

-- the organisation's own templates: a state saved to start other operating models from (in any project)
CREATE TABLE IF NOT EXISTS proj.operating_model_templates (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    guid        uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    name        text NOT NULL,
    description text NOT NULL DEFAULT '',
    content     jsonb NOT NULL DEFAULT '{}'::jsonb,
    from_project text NOT NULL DEFAULT '',             -- the project it was saved from, by name (kept if that goes)
    created_by  text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS operating_model_templates_name ON proj.operating_model_templates (lower(name));   -- one name once: kept by the code, so an organisation restore never fails on it
