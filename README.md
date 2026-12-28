<p align="center"><img src="docs/images/github-banner.png" alt="EA Explorer: enterprise architecture you run yourself" width="100%"></p>

<p align="center"><a href="https://www.linkedin.com/in/gaurav-verma-2b8b141b/"><img src="https://img.shields.io/badge/Managed%20service%20and%20hosting-Contact%20me%20on%20LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="Contact for Managed Service and Hosting options"></a><br><b>EA Explorer installed, hosted and looked after for you: <a href="https://www.linkedin.com/in/gaurav-verma-2b8b141b/">Contact for Managed Service and Hosting options</a></b></p>

[![Licence: AGPL-3.0](https://img.shields.io/badge/licence-AGPL--3.0-blue)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/gauravvermaea/EA-Explorer?label=latest%20release)](https://github.com/gauravvermaea/EA-Explorer/releases/latest) [![Try it in the Lab](https://img.shields.io/badge/try%20it-in%20the%20Lab-2ea44f)](https://gauravvermaea.github.io/EA-Explorer/lab.html) [![Website](https://img.shields.io/badge/website-guides%20and%20tutorials-0a66c2)](https://gauravvermaea.github.io/EA-Explorer/)

**Who it is for:** enterprise architects and EA teams, from one architect on a laptop to an organisation on its own servers.
**Why:** no licence fees, your architecture stays on your own machines, and nothing is hidden: the code, the guides,
the tutorials and the tests are all here.

# EA Explorer

A free, open-source enterprise architecture platform you run yourself: a governed repository of your architecture,
the TOGAF ADM to change it, and your own AI to work on it with you.

**Latest release: [19.6.0](releases/19.6.0.md)**, what is in it and how to update; every release: [releases](releases/README.md) and [GitHub Releases](https://github.com/gauravvermaea/EA-Explorer/releases).

**Try it now, with nothing to install: [Launch the Lab](https://gauravvermaea.github.io/EA-Explorer/lab.html)**.

## Important links

| What | Where |
| --- | --- |
| The website: how to use it, guides, every report | [gauravvermaea.github.io/EA-Explorer](https://gauravvermaea.github.io/EA-Explorer/) |
| The deploy website: writes your install script | [gauravvermaea.github.io/EA-Explorer-Deploy](https://gauravvermaea.github.io/EA-Explorer-Deploy/) |
| The Lab: EA Explorer in your browser | [gauravvermaea.github.io/EA-Explorer/lab.html](https://gauravvermaea.github.io/EA-Explorer/lab.html) |
| Watch first: the 30-minute demo, EA Explorer from start to finish | [youtu.be/N18JiQhTgUY](https://youtu.be/N18JiQhTgUY) |
| Try it: EA Explorer's own screens on sample data, signed in as the administrator, nothing to install | [gauravvermaea.github.io/EA-Explorer-UI](https://gauravvermaea.github.io/EA-Explorer-UI/) |
| The tutorials | [gauravvermaea.github.io/EA-Explorer/tutorials](https://gauravvermaea.github.io/EA-Explorer/tutorials/index.html) |
| The code (this repository) | [github.com/gauravvermaea/EA-Explorer](https://github.com/gauravvermaea/EA-Explorer) |
| The deploy repository | [github.com/gauravvermaea/EA-Explorer-Deploy](https://github.com/gauravvermaea/EA-Explorer-Deploy) |
| The tutorials' repository | [github.com/gauravvermaea/EA-Explorer-Tutorials](https://github.com/gauravvermaea/EA-Explorer-Tutorials) |
| The videos | [youtube.com/@ea-explorer-os](https://www.youtube.com/@ea-explorer-os) |
| Common commands: every eax command with examples, one PDF | [COMMON-COMMANDS.pdf](COMMON-COMMANDS.pdf) |
| The videos website: every video to watch in your browser, without YouTube | [gauravvermaea.github.io/EA-Explorer-Videos](https://gauravvermaea.github.io/EA-Explorer-Videos/) |
| The videos to download (when YouTube cannot be reached) | [github.com/gauravvermaea/EA-Explorer-Videos](https://github.com/gauravvermaea/EA-Explorer-Videos) |

## What it does

- **Metamodels you control**: ArchiMate 4 and the TOGAF 10 content metamodel built in, or your own; versioned,
  reviewed through drafts and pushed down to the models that use them.
- **A repository you can trust**: models of entities and relationships, private changes until committed, history,
  tags, comparison, child models merged back after review, data quality scores and rules.
- **Views and reports from the data itself**: 154 ready-made reports and dashboards, 58 viewpoints (each as diagram,
  catalogue, heat map or matrix), gap and impact analysis, your own reports, an OData feed for Power BI and Excel,
  drawn views in the built-in draw.io.
- **Architecture projects on the TOGAF ADM**: 19 kinds of project (from a transformation to agile sprints, risk and
  security, and data governance), stakeholders and key questions, principles, a plan, documents, governance records
  and sign-off.
- **A library to start from**: industry reference models and packs, the TOGAF Government and Digital Business
  Reference Models, library projects and your organisation's own guides.
- **Bring your own AI**: an MCP server with about 140 tools and guided prompts; scenario planning and the games,
  Monte Carlo studies, and enterprise discovery, with every change previewed and the working done by EA Explorer.
- **Integration**: a REST API, signed webhooks, Excel and CSV, deliveries, push sources and OData sources.
- **Running it**: one `eax` command, health and alerts, tagged backups and restores, DR sites and site pairing,
  upgrades one release at a time, single sign-on through Keycloak.

Everything, area by area: [docs/capabilities.md](docs/capabilities.md), and the
[Features page](https://gauravvermaea.github.io/EA-Explorer/) on the website.

## Get it running

- **The Lab: try it in your browser, nothing installed**: **[Launch the Lab](https://gauravvermaea.github.io/EA-Explorer/lab.html)**
  opens your own private EA Explorer in a GitHub Codespace on your own GitHub account (its free monthly allowance is
  enough), with the Protea Insurance sample data, no sign-in and full admin rights. It runs the latest release and is
  ready in about 10 minutes; backups, upgrades, Jenkins and a few other heavy parts are greyed there. Keep real data
  out of it, and delete the codespace when you are done.
- **The deploy repository**: **[EA-Explorer-Deploy](https://github.com/gauravvermaea/EA-Explorer-Deploy)** holds the
  ready-made compose files and scripts to run the published images; its
  **[deploy page](https://gauravvermaea.github.io/EA-Explorer-Deploy/)** asks a few questions and writes your own
  script: a laptop or a server, AWS or Azure, backups, DR and upgrades.
- **The releases**: [GitHub Releases](https://github.com/gauravvermaea/EA-Explorer/releases) (what installations
  upgrade to) and [every release's notes](releases/README.md).
- **From this repository, on a laptop** (Docker Desktop or Docker Engine with Compose v2; 4 cores, 16 GB of memory,
  about 15 GB of disk). On Windows, in PowerShell or Command Prompt in this folder:

  ```powershell
  .\eax clean-run          # the first time (and after taking a new version): builds and starts everything
  .\eax trust              # optional, once: trust the local certificate, so the browser gives no warning
  .\eax run --wait-all     # every time after: starts it again, keeps your data, waits until all is up
  ```

  On Linux or macOS the same with `./eax.sh` (`./eax.sh clean-run`, `./eax.sh run`). The first start takes 5 to 15
  minutes. Then open **https://localhost/** and sign in as `eaadmin`; `.\eax logins` prints the laptop's sign-ins.
  A server, the cloud and every step in detail: [docs/running-on-a-laptop.md](docs/running-on-a-laptop.md) and
  [docs/starting.md](docs/starting.md).

### Important commands

| Command | What it does |
| --- | --- |
| `.\eax run` / `.\eax up` | Start (and rebuild what changed), keeping your data |
| `.\eax stop` | Stop everything, keeping your data |
| `.\eax status` | Every container's state, the disks and any problem with its error code |
| `.\eax url` / `.\eax logins` | The addresses / the sign-ins |
| `.\eax console` | Something wrong? A numbered menu to get it back up |
| `.\eax backup [tag]` / `.\eax backups` | A backup now / every backup |
| `.\eax restore` | Choose a backup and what to restore |
| `.\eax upgrade` | Move to the next release, one at a time, backed up first |
| `.\eax deploy` | Deploy to another server, or a new machine in the cloud |
| `.\eax help` | Every command by group; `.\eax help <command>` shows one in full |

Every command and the console: [docs/command-line-and-console.md](docs/command-line-and-console.md). Every command on
one sheet, with examples and the recipes for a DR copy, DNS and certificates: [COMMON-COMMANDS.pdf](COMMON-COMMANDS.pdf).

## Learn it

- **The website**: [gauravvermaea.github.io/EA-Explorer](https://gauravvermaea.github.io/EA-Explorer/): a How do I
  page for every task, guides, concepts, every report explained, and 33 printed guides, among them four books: the
  project types guide, scenario planning and Monte Carlo with your AI, discovery with your AI, and the Architect's
  Bible. The same documentation is inside EA Explorer (**Documentation**, beside your name).
- **Tutorials**: learn it by doing it on the sample data, a path for each role, each lesson with its files and answers
  ([the website's Tutorials](https://gauravvermaea.github.io/EA-Explorer/tutorials/index.html); their own repository,
  [EA-Explorer-Tutorials](https://github.com/gauravvermaea/EA-Explorer-Tutorials), CC BY 4.0). Videos: [YouTube](https://www.youtube.com/@ea-explorer-os), or without YouTube on [the videos website](https://gauravvermaea.github.io/EA-Explorer-Videos/).
- **Common commands**: every eax command with examples, and the recipes for a DR copy, DNS and certificates, on one sheet: [COMMON-COMMANDS.pdf](COMMON-COMMANDS.pdf).
- **Every document in this repository**, with what each covers: [docs/index.md](docs/index.md).

## For developers

How it is built: [docs/architecture.md](docs/architecture.md) and [AGENTS.md](AGENTS.md); the database:
[docs/database.md](docs/database.md); testing: [docs/testing.md](docs/testing.md); every decision:
[docs/decisions.md](docs/decisions.md); every story: [docs/build-phases.md](docs/build-phases.md); open items:
[docs/todo.md](docs/todo.md); the published images: [docs/images.md](docs/images.md).

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first: an issue before a pull request, every
commit signed off (Developer Certificate of Origin), contributions under AGPL-3.0, and the rules every change keeps.
Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md); report security problems privately
([SECURITY.md](SECURITY.md)). **Licence**: AGPL-3.0 (see [LICENSE](LICENSE)); the open-source products it runs keep
their own licences ([docs/licences.md](docs/licences.md)).
