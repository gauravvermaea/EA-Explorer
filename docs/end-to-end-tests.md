# End-to-end tests: the story and the API scenarios

What EA Explorer's end-to-end testing does, who takes part, and where to see how it went (D1019, D1026, D1029). Two
kinds of test go from one end of a piece of work to the other, as people would do it:

- **The story**: one connected piece of work told through the screens, in a real browser, by six people taking turns.
- **The API scenarios**: each screen's or workflow's calls, in the order the screen makes them, without a browser,
  positive and negative.

Both run in every Full test (System admin › Tools › Self-test › Run › Full test, `eax test full`, and
`eax clean-restart-full-test`), and each can run alone: `eax test story`, `eax test api-scenario`. Everything they do
happens inside the run's own test data (models, a project and test accounts named `self_test_<run>_…`), so nothing
else in the installation changes, and the run's end removes that data.

## Where to see it

| What | Where | Who |
|---|---|---|
| This page, the story scene by scene, every API scenario step by step | Documentation › End-to-end tests; [The story](story.md); [API scenarios](api-scenarios.md) | Everyone signed in |
| The story of each run: every scene's picture, Play, the captions and pictures as a zip, the whole story as a video; with no run yet, the plan | System admin › Tools › Self-test › Story | Whoever runs the self-test (system.operate) |
| Every API scenario with how it went in a run (the latest by default), found by id, screen, kind or how it went | System admin › Tools › Self-test › API scenarios | Whoever runs the self-test (system.operate) |
| Each run's results, failures explained, the report as HTML and Excel | System admin › Tools › Self-test › History | Whoever runs the self-test (system.operate) |

## The story: Northwind Insurance modernises claims

Northwind Insurance moves its claims handling onto new systems. The admin, the model admin, the project lead, the
architect, the approver and the stakeholder, each the run's own test account with that role, take turns in one browser.
Each scene is one person doing one thing on a screen; a picture is kept after every scene, and the captions and the
pictures are the material for a video of the whole app.

9 parts, 106 scenes:

1. The admin sets up the team (11 scenes): the people and their roles; each person signs in; the architect records their TOGAF skills.
2. The model admin builds the current state (16 scenes): applications entered and loaded from Excel, the grid, graph and
   draw.io, and a draft merged back.
3. The project lead starts the transformation project (13 scenes): a full TOGAF cycle, the team, the plan, a task, the
   board's meeting, and a survey the architect answers.
4. The architect explores (14 scenes): search, the libraries, the enterprise repository, gaps between the current state
   and the draft, and how an AI connects through MCP.
5. The admin looks after the installation (looking only) (9 scenes): health, containers, jobs, alerts, backups and site
   pairings, the command centre: looked at, nothing changed.
6. The business picture (11 scenes): the Business Model Canvas, a customer journey, a tracking sheet, gaps, Monte Carlo,
   an architecture trade-off weighed and decided, a decision in the governance log.
7. Documents, ADM phases and sign-off (13 scenes): the architecture vision rejected, sent again with the costs and
   approved; phase A and the project marked complete; a question to the service desk.
8. Northwind sets up its EA capability (8 scenes): an Establish or evolve the EA capability project made from its
   card, its target model from the EA capability model template, the twelve key questions it suggests (what the
   capability supports, its parts, the type of team, how success is measured); its home warns until they are accepted,
   and one answered and accepted leaves eleven.
9. Wrap-up (11 scenes): the stakeholder reads the project and downloads its report; the documentation searched,
   including this page; then, with all the work done, the model admin commits it and backs the model up, adds a
   mistake, puts the backup back, and the mistake is gone while Northwind's applications stay.

Rules the story keeps:

- Admin screens are only looked at: opened, searched, downloaded from, never changed (a unit test checks every step).
- A part that fails stops the story; the parts after it are recorded as skipped, with why.
- Every screen of the web app is opened by the story, or listed with why it is left out (a unit test checks it).

## The API scenarios

180 scenarios: 105 positive, 75 negative, over the models, Agile sprints and scenario planning (D1345), the report screens proven on known data (D1267), the Reference library's books and reference material as a zip or a folder (D1269), model content (XML exchange among it), projects and their tabs (architecture trade-offs among them), governance,
reports, imports, surveys, the service desk, operating models, industry packs from GitHub, and the admin screens'
own calls.

- **Positive**: the scenario makes its own data, reads it back and checks it field by field, changes it, checks again,
  and after removing it checks it is gone.
- **Negative**: a wrong value, a missing field or the wrong role: the scenario checks the status, the words of the
  message, and that nothing was saved.
- Every scenario's clean-up runs even when a step fails. What the API cannot delete is recorded as the run's test data
  and removed at the run's end.
- Scenarios that touch the installation's own settings run only with the risky suite (`--risky`, D927).

## How it went

Each run's outcome for each scene and each scenario is kept with the run: passed, failed (with what was asked and what
came back), a warning, or skipped (with why). A failed run can be repeated with only what failed (History › Repeat).
