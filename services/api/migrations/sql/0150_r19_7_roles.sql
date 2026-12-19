-- =====================================================================================
-- 0150_r19_7_roles: Release 19.7, the roles (D1247; owner, 17 Dec 2026, 19:53: "add new roles - Model admin, Project
--   admin, architect (currently user) and project manager"). No version change.
--   * The global role User is shown as Architect: its name only. Its code stays 'user', so every mapping, model role,
--     row-level rule and signed-in session keeps working; the new Keycloak role eax-architect gives it too, beside
--     eax-user (which every new person still has).
--   * The Project Manager, a project role: proj.members takes 'project-manager'. What it may do is the API's
--     (eax/projects.py MANAGERS, PLANNERS); no new rule in the database.
--   Tables and data only; no logic (D248).
-- =====================================================================================

UPDATE core.app_roles
   SET name = 'Architect',
       description = 'May sign in; works on the models and projects where they are given a role (called User before Release 19.7)'
 WHERE code = 'user';

INSERT INTO core.role_mappings (keycloak_role, app_role, created_by)
VALUES ('eax-architect', 'user', 'system:migration')
ON CONFLICT DO NOTHING;

ALTER TABLE proj.members DROP CONSTRAINT IF EXISTS members_role_check;
ALTER TABLE proj.members ADD CONSTRAINT members_role_check
    CHECK (role IN ('project-admin', 'lead-architect', 'project-manager', 'architect', 'model-admin', 'model-sub-admin',
                    'stakeholder'));
