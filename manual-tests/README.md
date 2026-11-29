# Manual tests

What the automated tests cannot do: people, phones, other apps, two sites at once, real clouds, and your own AI
through MCP. The owner, 29 Nov 2026: "make a manual test folder which we will check in ... Each having it's test data
and steps"; "Test steps in excel"; "Where possible test data can be uploaded as a project or model".

**The steps: [manual-tests.xlsx](manual-tests.xlsx)**, one sheet per area, with a Result drop-down (Pass, Fail,
Blocked, Not run), Notes, Tested by and Date, and a Summary sheet that counts them. Commit it with your results.

| Folder | What is in it |
|---|---|
| [data/](data) | `protea-claims-model.zip`: the test model (32 entities, 34 relationships, ArchiMate 4) in EA Explorer's CSV import format: uploaded on a model's Import and export tab (sheet 00 Setup) |
| [01-discovery/](01-discovery) | Two Protea documents for the AI to discover from (a Word overview with a decision and a dispensation, an Excel inventory), one marked NOT FOR AI USE, and PROMPT.txt |
| [02-site-mirror/](02-site-mirror) | The second site's settings (other ports, its own Docker project) |
| [04-monte-carlo/](04-monte-carlo) | `monte-carlo-inputs.xlsx`: the four studies' inputs and the expected results worked out by EA Explorer's own engine; PROMPT.txt for the AI |
| [05-ai-mcp/](05-ai-mcp) | PROMPTS.md: each prompt to type, and what should happen |
| [06-scenario-planning/](06-scenario-planning) | PROMPT.txt with the options, futures and scores, and the answer worked by hand |

Every area has a folder with its steps in STEPS.md (the same as its sheet), beside its test data if it has any:
00-setup, 01-discovery, 02-site-mirror, 03-dr, 04-monte-carlo, 05-ai-mcp, 06-scenario-planning, 07-upgrade, 08-cloud,
09-deploy-page, 10-website-and-search, 11-other-manual-checks.

**Adding a case**: write it in [cases.py](cases.py), then `python tools/manual_tests.py` (it writes manual-tests.xlsx
and cases.json); `eax dev check` fails while they are out of step. The test model: change `data/protea-claims-model.zip`
and the counts in 00 Setup together.

The older hand checks (R9.7, the authenticator) are in [docs/manual-tests.md](../docs/manual-tests.md) and in sheet 11.
