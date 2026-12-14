# EA Explorer

A free, open-source enterprise architecture platform you run yourself: a governed repository of your architecture,
the TOGAF ADM to change it, and your own AI to work on it with you.

**Status: version 19.0.1, made 14 Dec 2026.** Latest release: [Release 19](releases/19.0.1.md): the Lab, EA Explorer to try in your browser, launched from the website ([19.0.1](releases/19.0.1.md): the Lab put right and opened from the release, and the quick test; [19.0.0](releases/19.0.0.md)). Before it: [Release 18](releases/18.0.0.md) ([18.0.1](releases/18.0.1.md): the DNS guide in the printed guides; [18.0.0](releases/18.0.0.md): what 17.1.1 left open put right: the tutorials done on the screens, the images check every month, the site sync and the restore made sturdier; the Tutorials tab since [17.1.1](releases/17.1.1.md) on the Self-test page, filmed only when asked; the tutorials since [17.1.0](releases/17.1.0.md): 80 lessons in 14 paths, with their files and workbooks, inside EA Explorer as on the website; the documentation made again in [17.0.2](releases/17.0.2.md); industry packs from GitHub with their models since [17.0.1](releases/17.0.1.md); the videos on the [YouTube channel](https://www.youtube.com/@ea-explorer-os) and operating models since [17.0.0](releases/17.0.0.md)); every release: [releases](releases/README.md).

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

Every command and the console: [docs/command-line-and-console.md](docs/command-line-and-console.md).

## Learn it

- **The website**: [gauravvermaea.github.io/EA-Explorer](https://gauravvermaea.github.io/EA-Explorer/): a How do I
  page for every task, guides, concepts, every report explained, and 33 printed guides, among them four books: the
  project types guide, scenario planning and Monte Carlo with your AI, discovery with your AI, and the Architect's
  Bible. The same documentation is inside EA Explorer (**Documentation**, beside your name).
- **Tutorials**: learn it by doing it, on the Protea Insurance sample data: [the Tutorials section of the website](https://gauravvermaea.github.io/EA-Explorer/tutorials/index.html),
  a path for each role, each tutorial a lesson with its starting files and answers. The lessons and their files are
  kept in their own repository, [EA-Explorer-Tutorials](https://github.com/gauravvermaea/EA-Explorer-Tutorials)
  (CC BY 4.0), so this one does not carry them.
- **Videos**: the YouTube channel [EA Explorer](https://www.youtube.com/@ea-explorer-os).
- **Common commands**, ready to copy (the maintenance page, restarts, a DR copy, DNS and certificates): [COMMON-COMMANDS.md](COMMON-COMMANDS.md).
- **Every document in this repository**, with what each covers: [docs/index.md](docs/index.md).
- **The detailed summary**: the full README as it was, with every release, the quick start in full and every
  command: [docs/readme-in-full/README.md](docs/readme-in-full/README.md).

## For developers

How it is built: [docs/architecture.md](docs/architecture.md) and [AGENTS.md](AGENTS.md); the database:
[docs/database.md](docs/database.md); testing: [docs/testing.md](docs/testing.md); every decision:
[docs/decisions.md](docs/decisions.md); every story: [docs/build-phases.md](docs/build-phases.md); open items:
[docs/todo.md](docs/todo.md); the published images: [docs/images.md](docs/images.md).

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first: an issue before a pull request, every
commit signed off (Developer Certificate of Origin), contributions under AGPL-3.0, and the rules every change keeps.
Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md); report security problems privately
([SECURITY.md](SECURITY.md)).

## Licence

AGPL-3.0 (see [LICENSE](LICENSE)). The open-source products it runs keep their own licences
([docs/licences.md](docs/licences.md)).
