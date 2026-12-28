-- DR-04 Dependency counts and hot spots: each entity's dependencies counted once for all entities (D1313).
-- The full test of 27 Dec 2026 (owner, 19:36: "FAILED reports: DR-04 Dependency counts and hot spots as super-admin:
-- not loaded after 120 seconds"): rpt.dr_fan counted with two sub-queries per entity, each reading
-- rpt.dependency_edges (every relationship of every model, through rpt.f_relationships) again: 7 seconds for the
-- reports suite's 33 entities, past 120 seconds across the test database's models. Now the edges are read once and
-- counted by provider and by dependant, then joined. The same columns, in the same order and of the same types, so
-- the dataset Reports builds on it (dr_fan_heat) and the grant to eax_report stay as they are.
CREATE OR REPLACE VIEW rpt.dr_fan AS
WITH d AS MATERIALIZED (SELECT provider, dependant FROM rpt.dependency_edges),
dn AS (SELECT provider AS entity_id, count(DISTINCT dependant) AS dependants FROM d GROUP BY provider),
up AS (SELECT dependant AS entity_id, count(DISTINCT provider) AS depends_on FROM d GROUP BY dependant)
SELECT e.model_id, e.model_name, e.entity_type, e.type_domain AS domain, e.display_id, e.name, s.criticality, s.lifecycle,
       coalesce(dn.dependants, 0) AS dependants,
       coalesce(up.depends_on, 0) AS depends_on,
       e.link
  FROM rpt.entities e
  LEFT JOIN rpt.entity_std s ON s.entity_id = e.entity_id
  LEFT JOIN dn ON dn.entity_id = e.entity_id
  LEFT JOIN up ON up.entity_id = e.entity_id;
