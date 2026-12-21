-- =====================================================================================
-- 0152_ea_capability_questions: suggested key questions for a kind of project (D1262; owner, 21 Dec 2026: "In the
--   project type to establish EA capability add this: if it's to support strategy, portfolio, projects or solutions;
--   items from the capability model; type of team; success measures", answered: key questions only, warn only, this
--   kind of project only). No version change.
--   * proj.key_questions.template_key: the template's suggestion a question was made from ('' for one written in the
--     project), so the project home can warn while a suggested question is not accepted, whatever its words became.
--   * The shipped "Establish or evolve the EA capability" template gets its 12 suggested key questions, the same as
--     eax/seed/project_templates.json (a test keeps the two the same), and the sentence about them in its
--     description. A Super Admin's own questions are kept: only a template with none gets them; a changed description
--     is kept.
--   Tables and data only; no logic (D248).
-- =====================================================================================

ALTER TABLE proj.key_questions ADD COLUMN IF NOT EXISTS template_key text NOT NULL DEFAULT '';

UPDATE proj.project_templates
   SET spec = spec || jsonb_build_object('key_questions', $q$[
 {
  "key": "what-it-serves",
  "question": "Which work will the EA capability support: strategy, portfolio, projects or solutions, and which comes first?",
  "asked_by": "Chief Information Officer",
  "approach": "Name each kind of work it supports (strategy, portfolio, projects, solutions), the decisions it informs in each, and the order of priority. Record them as the goals of the target EA practice model and in the charter."
 },
 {
  "key": "expected-outcomes",
  "question": "What is the EA capability expected to achieve, for whom, and why now?",
  "asked_by": "Chief Information Officer",
  "approach": "The business outcomes it serves, the sponsor who expects each, and what it costs the organisation not to have it; written as goals and outcomes."
 },
 {
  "key": "depth-and-breadth",
  "question": "How broad and how deep should the architecture work go?",
  "asked_by": "Chief Architect",
  "approach": "Which parts of the enterprise (business units, value streams), which domains (business, data, application, technology) and to what level of detail for each; shown on a capability map. Say how far ahead the plans look."
 },
 {
  "key": "capability-model",
  "question": "Which parts of the EA capability are in place today, and which must be built or improved?",
  "asked_by": "Chief Architect",
  "approach": "For each part of the capability (purpose and objectives, principles, governance, processes and their touch-points, the team and its skills, content framework and metamodel, repository and tools): today's state, the target and the gap, with its priority. Use the maturity survey and a capability heat map of the EA practice."
 },
 {
  "key": "team-type",
  "question": "How will the EA team be organised: function-centric, strategy-centric or IT-centric?",
  "asked_by": "Chief Information Officer",
  "approach": "Choose one and say why it fits today's objectives. Function-centric: architects sit in the business functions they serve. Strategy-centric: the team reports to strategy and serves the whole enterprise. IT-centric: the team sits within IT delivery. Say who it reports to and when the choice is reviewed, since a team can move from one model to another as objectives change. Show it on an organisation map."
 },
 {
  "key": "roles-skills-capacity",
  "question": "Which roles and skills does the capability need, how many people, and how will the gaps be filled?",
  "asked_by": "Chief Architect",
  "approach": "Roles and responsibilities, the skills each needs (technical, business and people skills), the people needed against the people there are, and how the gap is closed: recruiting, training, mentoring or contracting."
 },
 {
  "key": "governance",
  "question": "How will architecture decisions be governed?",
  "asked_by": "Architecture board",
  "approach": "Who decides what, through which board and how often; how compliance is checked and dispensations are granted; how decisions and risks are recorded and reported."
 },
 {
  "key": "touch-points",
  "question": "Where does architecture join the organisation's existing processes?",
  "asked_by": "Programme management office",
  "approach": "The points where architecture gives input or approval in strategy planning, portfolio and programme management, project start-up, budgeting, operations and risk management, with who is involved at each."
 },
 {
  "key": "principles",
  "question": "Which architecture principles will guide decisions, and who agreed them?",
  "asked_by": "Architecture board",
  "approach": "The principles, each with its rationale and implications, agreed by the architecture board and the sponsor; kept on the project's Principles tab."
 },
 {
  "key": "content-and-repository",
  "question": "What will the repository hold, in which framework, with which tools, and who keeps it current?",
  "asked_by": "Architects",
  "approach": "The content framework and metamodel (as shipped, or tailored), the information the capability manages and its sources, the tools, and who owns keeping each part current; connectors where a system already holds the data."
 },
 {
  "key": "success-measures",
  "question": "How will success be measured?",
  "asked_by": "Chief Information Officer",
  "approach": "Three to six measures tied to the objectives (for example: investment decisions informed by architecture before funding, applications retired or reused, time to approve a design, stakeholder satisfaction, maturity score), each with a baseline, a target, an owner and how often it is reviewed. Add them as the project's own KPIs so they are tracked over time."
 },
 {
  "key": "roadmap",
  "question": "In which order will the capability be built, and what does each step deliver?",
  "asked_by": "Chief Architect",
  "approach": "A roadmap of work packages from today's capability to the target, each tied to a gap and an objective, with early steps that show value quickly; and how the capability is sustained and promoted once it is in place."
 }
]$q$::jsonb)
 WHERE code = 'ea-capability' AND NOT (spec ? 'key_questions');

UPDATE proj.project_templates
   SET description = $d$Sets up or improves the organisation's own enterprise architecture capability: Preliminary in full (principles, governance, the repository, roles and skills, the tailored framework), an assessment of how mature the practice is, the target capability and the roadmap to it, and its governance. Its key questions cover what the capability supports (strategy, portfolio, projects or solutions), its parts, the type of team and how success is measured.$d$
 WHERE code = 'ea-capability' AND description = $d$Sets up or improves the organisation's own enterprise architecture capability: Preliminary in full (principles, governance, the repository, roles and skills, the tailored framework), an assessment of how mature the practice is, the target capability and the roadmap to it, and its governance.$d$;
