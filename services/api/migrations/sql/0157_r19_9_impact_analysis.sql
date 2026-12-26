-- =====================================================================================
-- 0157_r19_9_impact_analysis: SR-22 Impact analysis loads in seconds, not minutes (the full test of 26 Dec 2026:
--   "SR-22 Impact analysis as super-admin: not loaded after 120 seconds"; 25 Dec: 117 seconds). The path's names were
--   looked up for every row of the answer in rpt.entities, which is rpt.f_entities(): every entity the reader may see,
--   read again for each path. Now each entity's name is read once, and the path's names are carried along the way.
--   The same rows, the same columns.
-- =====================================================================================

CREATE OR REPLACE VIEW rpt.sr22_impact AS
WITH RECURSIVE ent AS MATERIALIZED (
    SELECT entity_id, name FROM rpt.entities
), edge AS MATERIALIZED (
    SELECT model_id, source_id AS provider, target_id AS dependant, relationship_type FROM rpt.relationships
     WHERE lower(relationship_type_code) IN ('serving', 'realization', 'assignment', 'triggering', 'flow', 'influence', 'supports')
    UNION ALL
    SELECT model_id, target_id, source_id, relationship_type FROM rpt.relationships
     WHERE lower(relationship_type_code) IN ('access', 'uses', 'runson')
), dep AS (
    SELECT e.model_id, e.provider AS root_id, e.dependant AS id, 1 AS depth, ARRAY[e.provider, e.dependant] AS path,
           e.relationship_type AS via, ARRAY[p.name, n.name]::text[] AS names
      FROM edge e LEFT JOIN ent p ON p.entity_id = e.provider LEFT JOIN ent n ON n.entity_id = e.dependant
    UNION ALL
    SELECT d.model_id, d.root_id, e.dependant, d.depth + 1, d.path || e.dependant, e.relationship_type,
           d.names || n.name::text
      FROM dep d JOIN edge e ON e.provider = d.id LEFT JOIN ent n ON n.entity_id = e.dependant
     WHERE d.depth < 4 AND NOT e.dependant = ANY (d.path)
)
SELECT d.model_id, r.model_name, r.name AS chosen_entity, r.entity_type AS chosen_type, d.depth, x.name AS dependant,
       x.entity_type AS dependant_type, d.via AS last_relationship,
       array_to_string(d.names, ' → ') AS path,
       x.link
  FROM dep d JOIN rpt.entities r ON r.entity_id = d.root_id JOIN rpt.entities x ON x.entity_id = d.id;
