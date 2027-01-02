"use strict";
const VERSION = "19.6.1", DEPLOY_REPO = "https://github.com/gauravvermaea/EA-Explorer-Deploy", REGISTRY = "ghcr.io/gauravvermaea/eaexplorer-", CODE_REPO = "https://github.com/gauravvermaea/EA-Explorer";
// the setup guides (D1028): eaxcli/setup.py's GUIDES, put in by tools/deploy_repo.py, the same list as System admin >
// Tools > Setup, eax setup <guide>, Jenkins' setup pipeline and the written guides (guides/setup/ here)
const SETUP_GUIDES = [{"id":"laptop","title":"A laptop","for":"EA Explorer on your own computer, to try it or to work alone","doc":"guides/setup/laptop.md","windows_only":false,"params":[],"steps":[{"title":"Docker runs","say":"Docker Desktop installed and started; at least 16 GB of memory.","command":"check","check":"docker","windows":".\\eax check","unix":"./eax.sh check"},{"title":"The config file","say":"Answers laptop and password (or certificate).","command":"init laptop --password","check":"config","windows":".\\eax init laptop --password","unix":"./eax.sh init laptop --password"},{"title":"Start","say":"The core first (a few minutes), the rest in the background.","command":"up","check":"running","windows":".\\eax up","unix":"./eax.sh up"},{"title":"Trust the certificate","say":"The browser stops warning about the laptop's own certificate.","command":"trust","check":"","windows":".\\eax trust","unix":"./eax.sh trust"},{"title":"Check it","say":"The smoke test: every role signs in, every area answers.","command":"test smoke","check":"","windows":".\\eax test smoke","unix":"./eax.sh test smoke"},{"title":"Sign in","say":"https://localhost: the logins are printed by eax logins.","command":"logins","check":"","windows":".\\eax logins","unix":"./eax.sh logins"}]},{"id":"lite","title":"EA Explorer Lite","for":"EA Explorer for one person on their own Windows desktop: this computer only, no sign-in, a tray icon (D1078); Windows only for now (D1086)","doc":"guides/setup/lite.md","windows_only":true,"params":[],"steps":[{"title":"The Lite install","say":"On the deploy page, EA Explorer Lite: download ea-explorer-lite.cmd and double-click it. It finds Docker Desktop (or installs it from Docker's own installer), makes Lite's settings, gets the images, starts EA Explorer Lite, puts its tray app in the Start menu and opens the browser.","command":"","check":"","windows":"","unix":""},{"title":"Or by hand","say":"Docker Desktop running (Docker Compose 2.24.4 or later); Lite's settings: every password strong and random, never shown.","command":"init lite","check":"config","windows":".\\eax init lite","unix":""},{"title":"Start","say":"The core first, then the rest; https://localhost/ opens with no sign-in.","command":"up --wait-all","check":"running","windows":".\\eax up --wait-all","unix":""},{"title":"Trust the certificate","say":"The browser stops warning about Lite's own certificate.","command":"trust","check":"","windows":".\\eax trust","unix":""},{"title":"Back it up","say":"From the tray icon: Backup folder… (a OneDrive, Google Drive or Dropbox folder takes it off this computer), then Daily backup (the last 10 kept). Or now:","command":"backup","check":"","windows":".\\eax backup","unix":""}]},{"id":"lab","title":"The Lab","for":"EA Explorer to try in your browser, with nothing to install: your own copy in a GitHub Codespace, with the sample data and no sign-in (Release 19, D1171)","doc":"guides/setup/lab.md","windows_only":false,"params":[],"steps":[{"title":"Launch it","say":"On the website or the deploy page, Launch the Lab (top right): it says what the Lab needs, then I understand: open the Lab on GitHub. It needs a GitHub account (a free one is enough) and uses that account's free monthly Codespaces allowance; nothing is charged unless you have added a payment method on GitHub.","command":"","check":"","windows":"","unix":""},{"title":"Create the codespace","say":"GitHub asks you to sign in and to confirm creating the codespace (4 cores, 16 GB). It is yours alone: do not put real data in it.","command":"","check":"","windows":"","unix":""},{"title":"Wait for the first start","say":"Several minutes the first time: the terminal shows EA Explorer being fetched, started and the Protea Insurance sample loaded, then the address of the screens. Later starts take a minute or two.","command":"","check":"","windows":"","unix":""},{"title":"Open the screens","say":"The Ports tab, port 8000 (EA Explorer), opens it in a new tab with no sign-in: you are its one Super Admin. Reports are port 8001 and Documents 8002. Backups, updates, certificate and password rotation, the self-test, Jenkins and SonarQube are shown greyed: Not available in the Lab.","command":"","check":"","windows":"","unix":""},{"title":"Learn with it","say":"The tutorials say whether each works in the Lab (most do); the videos show the same screens.","command":"","check":"","windows":"","unix":""},{"title":"Delete it when you are done","say":"github.com/codespaces > the codespace > Delete: a stopped codespace keeps using your free storage.","command":"","check":"","windows":"","unix":""}]},{"id":"server","title":"A server","for":"EA Explorer for a team, on a Linux server with Docker","doc":"guides/setup/server.md","windows_only":false,"params":[{"key":"HOSTNAME","label":"The name people open EA Explorer at","example":"ea.example.org","optional":false},{"key":"CERT_FILE","label":"The certificate file (PEM)","example":"C:/certs/ea.crt","optional":false},{"key":"KEY_FILE","label":"Its private key file (PEM, no password)","example":"C:/certs/ea.key","optional":false}],"steps":[{"title":"Docker runs","say":"Docker Engine and the compose plugin on the server.","command":"check","check":"docker","windows":".\\eax check","unix":"./eax.sh check"},{"title":"The config file","say":"Server mode: strong passwords made; certificates chosen by default; the name people open (<HOSTNAME>), with DNS records for it, reports.<HOSTNAME> and docs.<HOSTNAME>.","command":"init server --certificate --hostname <HOSTNAME>","check":"config","windows":".\\eax init server --certificate --hostname <HOSTNAME>","unix":"./eax.sh init server --certificate --hostname <HOSTNAME>"},{"title":"The organisation's certificate","say":"Covering <HOSTNAME>, reports.<HOSTNAME> and docs.<HOSTNAME>, from files on this machine: checked, then used at once (or upload it on System Admin > Secrets after the start; guide: certificates).","command":"certs front install --cert <CERT_FILE> --key <KEY_FILE>","check":"","windows":".\\eax certs front install --cert <CERT_FILE> --key <KEY_FILE>","unix":"./eax.sh certs front install --cert <CERT_FILE> --key <KEY_FILE>"},{"title":"The operators' group","say":"Linux, once, at the server's terminal (D1373): sudo asks for your password. It makes the group eax-operators (the people who may read, copy and replace the backups, imports and exports by hand; nobody else may), puts you in it and sets EA Explorer's folders right; no new log-in is needed. From then on up, restart and the clean restarts never ask for a password, so they run in the background (nohup too); until it has been run they stop and say so. To add someone: sudo usermod -aG eax-operators <their user>, then they log in again. Browser users use System Admin > Backups. Nothing to do on Windows or macOS.","command":"setup-groups","check":"","windows":".\\eax setup-groups","unix":"./eax.sh setup-groups"},{"title":"Start","say":"The core, then the rest.","command":"up --wait-all","check":"running","windows":".\\eax up --wait-all","unix":"./eax.sh up --wait-all"},{"title":"Backups","say":"The nightly backup and where it goes (guide: backups).","command":"backups","check":"","windows":".\\eax backups","unix":"./eax.sh backups"},{"title":"Check it","say":"The full test, once.","command":"test full","check":"","windows":".\\eax test full","unix":"./eax.sh test full"}]},{"id":"remote","title":"Any server over SSH","for":"EA Explorer put on another machine from this one (no cloud-specific code, D746)","doc":"guides/setup/remote.md","windows_only":false,"params":[],"steps":[{"title":"The plan","say":"Which machine, how to reach it, laptop or server: the wizard asks.","command":"deploy --console --plan","check":"","windows":".\\eax deploy --console --plan","unix":"./eax.sh deploy --console --plan"},{"title":"Deploy","say":"The code, the config file and the start, over SSH.","command":"deploy --console --yes","check":"","windows":".\\eax deploy --console --yes","unix":"./eax.sh deploy --console --yes"},{"title":"It appears in the site picker","say":"Sites > the new site, green within five minutes.","command":"","check":"","windows":"","unix":""}]},{"id":"new-machine","title":"A new machine","for":"A machine made ready for EA Explorer: Docker, disk, folders, network","doc":"guides/setup/new-machine.md","windows_only":false,"params":[],"steps":[{"title":"Docker","say":"Docker installed; at least 16 GB of memory and 100 GB of disk for a server.","command":"check","check":"docker","windows":".\\eax check","unix":"./eax.sh check"},{"title":"Folders","say":"Where data, backups and logs live (EAX_DATA_DIR, EAX_BACKUP_DIR, EAX_LOGS_DIR).","command":"folders","check":"","windows":".\\eax folders","unix":"./eax.sh folders"},{"title":"Network","say":"Port 443 open to people; nothing else needs to be.","command":"","check":"","windows":"","unix":""},{"title":"Then","say":"The laptop or server guide.","command":"","check":"","windows":"","unix":""}]},{"id":"backups","title":"Backups","for":"What is backed up, when, where to keep it, and checking it works","doc":"guides/setup/backups.md","windows_only":false,"params":[{"key":"TAG","label":"A word to name the backup","example":"before-upgrade","optional":true},{"key":"PACK","label":"The folder for the DR pack","example":"D:/dr-packs","optional":false}],"steps":[{"title":"A backup now","say":"Every database, the files, the config file; <TAG> names it.","command":"backup <TAG>","check":"","windows":".\\eax backup <TAG>","unix":"./eax.sh backup <TAG>"},{"title":"The list","say":"Newest first, with its size and whether it was checked.","command":"backups","check":"","windows":".\\eax backups","unix":"./eax.sh backups"},{"title":"Check one restores","say":"A trial restore into scratch copies: nothing live touched.","command":"verify","check":"","windows":".\\eax verify","unix":"./eax.sh verify"},{"title":"Off this machine","say":"A DR pack in <PACK>, to keep elsewhere (guide: DR site).","command":"dr-pack <PACK>","check":"","windows":".\\eax dr-pack <PACK>","unix":"./eax.sh dr-pack <PACK>"},{"title":"The backup and restore test","say":"Made, backed up, removed, restored, compared.","command":"test backup-restore","check":"","windows":".\\eax test backup-restore","unix":"./eax.sh test backup-restore"}]},{"id":"restores","title":"Restores","for":"A model, a project, a part or everything put back","doc":"guides/setup/restores.md","windows_only":false,"params":[{"key":"BACKUP","label":"A backup's name, or latest","example":"latest","optional":false}],"steps":[{"title":"A model","say":"Model Admin > the model > Backups > Restore (over itself or as a new model).","command":"","check":"","windows":"","unix":""},{"title":"A project","say":"The project's About tab > Back up and restore.","command":"","check":"","windows":"","unix":""},{"title":"A part","say":"Backups > a backup > Restore > the databases, the files or the config (<BACKUP>: a backup's name, or latest).","command":"restore <BACKUP> --what db","check":"","windows":".\\eax restore <BACKUP> --what db","unix":"./eax.sh restore <BACKUP> --what db"},{"title":"Everything","say":"Backups > a backup > Restore > everything: EA Explorer is read only meanwhile.","command":"restore <BACKUP> --what full","check":"","windows":".\\eax restore <BACKUP> --what full","unix":"./eax.sh restore <BACKUP> --what full"},{"title":"Check it","say":"The integrity check runs by itself after every restore (guide: database checks).","command":"db integrity","check":"","windows":".\\eax db integrity","unix":"./eax.sh db integrity"}]},{"id":"catastrophe","title":"A catastrophic failure","for":"The machine or its data is lost: what to do first, who to tell, what to check","doc":"guides/setup/catastrophe.md","windows_only":false,"params":[],"steps":[{"title":"Stop and look","say":"What is lost: the machine, the disk, the data, or only EA Explorer.","command":"status","check":"","windows":".\\eax status","unix":"./eax.sh status"},{"title":"Tell people","say":"The banner (System Admin > Banner) and the people who rely on it.","command":"","check":"","windows":"","unix":""},{"title":"The newest good backup","say":"On this machine, the share, or a DR pack kept elsewhere.","command":"backups","check":"","windows":".\\eax backups","unix":"./eax.sh backups"},{"title":"A DR site?","say":"If there is one, switch to it (guide: switch to DR).","command":"","check":"","windows":"","unix":""},{"title":"Otherwise rebuild","say":"On a new machine from the backup (guide: rebuild).","command":"","check":"","windows":"","unix":""}]},{"id":"rebuild","title":"Building an environment from a backup","for":"A new machine made from a backup or a DR pack, nothing lost","doc":"guides/setup/rebuild.md","windows_only":false,"params":[{"key":"PACK","label":"The folder for the DR pack","example":"D:/dr-packs","optional":false},{"key":"INSTALL","label":"The folder EA Explorer is put in on the new machine","example":"C:/EA-Explorer","optional":false}],"steps":[{"title":"The pack","say":"A DR pack (eax dr-pack) or a backup folder, with its env file.","command":"","check":"","windows":"","unix":""},{"title":"Docker on the new machine","say":"The new machine guide.","command":"check","check":"docker","windows":".\\eax check","unix":"./eax.sh check"},{"title":"Build and restore","say":"On the new machine, from the pack in <PACK> into <INSTALL>: the code, the config, the restore, compared.","command":"dr:eax-dr --pack <PACK> --install <INSTALL>","check":"","windows":".\\dr\\eax-dr.ps1 -Pack <PACK> -Install <INSTALL>","unix":"./dr/eax-dr.sh --pack <PACK> --install <INSTALL>"},{"title":"Check it","say":"The integrity check and the key items.","command":"db integrity","check":"","windows":".\\eax db integrity","unix":"./eax.sh db integrity"}]},{"id":"dr-site","title":"A DR site","for":"A second site kept up to date, ready to take over","doc":"guides/setup/dr-site.md","windows_only":false,"params":[],"steps":[{"title":"The DR site","say":"A server (the server guide) with the same release.","command":"","check":"","windows":"","unix":""},{"title":"A pairing key on the DR site","say":"System Admin > Site pairings > Make a key.","command":"","check":"","windows":"","unix":""},{"title":"Pair from the primary","say":"System Admin > Site pairings > Pair with a site: DR sync.","command":"","check":"","windows":"","unix":""},{"title":"Accept on the DR site","say":"It becomes read only, kept up to date every few minutes.","command":"","check":"","windows":"","unix":""},{"title":"Rehearse","say":"The restore drill, now and then.","command":"","check":"","windows":"","unix":""}]},{"id":"switch-to-dr","title":"Switching to DR and back","for":"The DR site takes over; later the primary comes back","doc":"guides/setup/switch-to-dr.md","windows_only":false,"params":[],"steps":[{"title":"Take over","say":"On the DR site: System Admin > Site pairings > the DR pairing > Stop and take over.","command":"","check":"","windows":"","unix":""},{"title":"Point people at it","say":"The address people open (DNS) moved to the DR site.","command":"","check":"","windows":"","unix":""},{"title":"Check it","say":"The integrity check runs by itself when it takes over.","command":"db integrity","check":"","windows":".\\eax db integrity","unix":"./eax.sh db integrity"},{"title":"Fail back","say":"Pair the other way (the DR site sends), then switch back the same way.","command":"","check":"","windows":"","unix":""}]},{"id":"pairings","title":"Sync and DR pairings","for":"Content sync or DR sync between two sites","doc":"guides/setup/pairings.md","windows_only":false,"params":[],"steps":[{"title":"A key on the receiving site","say":"System Admin > Site pairings > Make a key: shown once.","command":"","check":"","windows":"","unix":""},{"title":"Pair from the sending site","say":"Its address, the key, content or DR; by hand or by itself.","command":"","check":"","windows":"","unix":""},{"title":"Accept","say":"On the receiving site: commit by hand (look first) or by itself.","command":"","check":"","windows":"","unix":""},{"title":"Sync now","say":"On the sending site; the batches show what arrived and what was committed.","command":"","check":"","windows":"","unix":""}]},{"id":"upgrades","title":"Upgrades and rollbacks","for":"A new release put in, and taken back out if needed","doc":"guides/setup/upgrades.md","windows_only":false,"params":[{"key":"VERSION","label":"The version this installation runs now (step 1 shows it)","example":"17.1.1","optional":false}],"steps":[{"title":"Your version","say":"The version this installation runs, the update running or planned, and the history.","command":"update --status","check":"","windows":".\\eax update --status","unix":"./eax.sh update --status"},{"title":"A backup first","say":"Taken by the upgrade itself too; one now marks the moment before.","command":"backup","check":"","windows":".\\eax backup","unix":"./eax.sh backup"},{"title":"Upgrade one release","say":"From <VERSION> (what this installation runs now, read by the upgrade itself) to the next published release only: a full backup; the DR check (a copy restored beside this installation and tested); the upgrade (the new images pulled before anything stops, the release's database scripts, every container, the settings merged); then the test you chose. --from is only a check: plain eax upgrade reads the version itself, with both tests smoke, and asks only YES. A failed step stops and asks: roll back, or leave it to look at. The report: work/tests/upgrade-<time>/report.md.","command":"upgrade --from <VERSION> --dr-test smoke --test smoke","check":"","windows":".\\eax upgrade --from <VERSION> --dr-test smoke --test smoke","unix":"./eax.sh upgrade --from <VERSION> --dr-test smoke --test smoke"},{"title":"Several releases behind","say":"One release at a time, never skipping one: `eax upgrade latest` goes through each release after <VERSION> in turn up to the newest (the DR check once, each release's upgrade with its own backup and check, then the test once); or step 3 again for each release, each time from the version just reached. Nothing older than 14.8.0 can be upgraded.","command":"","check":"","windows":"","unix":""},{"title":"On Linux, from 19.6.1 or earlier","say":"Those releases keep their backup's copy of the config file where only root can read it, so their own DR check before the upgrade stops with Permission denied (D1383, D1399), and 19.6.0 also leaves root's files that 19.6.1's start refuses (D1398). Once, at a terminal: `./eax.sh setup-groups` (it asks for the sudo password), then this one upgrade as root, `sudo ./eax.sh upgrade --from <VERSION> --dr-test smoke --test smoke`, then `./eax.sh setup-groups` again so the folders are shared as EA Explorer keeps them. From 19.6.2 on, the upgrade runs as in step 3. Windows and macOS need none of this.","command":"","check":"","windows":"","unix":""},{"title":"With no internet: from a release pack","say":"A release pack made on a machine with internet and copied here (the Release packs guide): `eax upgrade --pack <the pack's folder>` checks it, makes sure it is the next release after <VERSION>, loads its images and uses its files; the same DR check, upgrade and test, nothing downloaded (an installation made from the deploy repository).","command":"","check":"","windows":"","unix":""},{"title":"Roll back if needed","say":"The release before: its code and its pre-upgrade backup put back. Work done since the upgrade is lost; the state you leave is backed up first and kept.","command":"rollback","check":"","windows":".\\eax rollback","unix":"./eax.sh rollback"},{"title":"Never one container at a time","say":"Every container's version, PostgreSQL's too, changes only with a release and only through this upgrade: never an image pulled, replaced or upgraded by hand. A release that needs a new major PostgreSQL version moves the data as part of its own upgrade (D1155).","command":"","check":"","windows":"","unix":""}]},{"id":"release-packs","title":"Release packs: install and upgrade with no internet","for":"A release whole in one folder (its files and every image), made where there is internet and used where there is none (D1196)","doc":"guides/setup/release-packs.md","windows_only":false,"params":[{"key":"RPACKS","label":"The folder the release pack is made in","example":"D:/packs","optional":false},{"key":"RELEASE","label":"The release to pack (latest: the newest)","example":"19.5.0","optional":false},{"key":"RPACK","label":"The release pack's folder","example":"D:/packs/eax-release-19.5.0","optional":false},{"key":"INSTALL","label":"The folder EA Explorer is put in on the new machine","example":"C:/EA-Explorer","optional":false}],"steps":[{"title":"Make the pack (with internet)","say":"On any machine with EA Explorer and internet: the release's deploy files from GitHub, every image it runs (ours and the others: PostgreSQL, Keycloak, Valkey, nginx, Mayan), its notes and a checksum for every file, into <RPACKS>/eax-release-<RELEASE>; several GB. Made on Windows it also holds eax's tools for Windows (uv and its Python). latest packs the newest release.","command":"release-pack make <RELEASE> --out <RPACKS>","check":"","windows":".\\eax release-pack make <RELEASE> --out <RPACKS>","unix":"./eax.sh release-pack make <RELEASE> --out <RPACKS>"},{"title":"Copy it across and check it","say":"Copy the whole folder (a USB drive, a share). On the machine without internet, every file is checked against its checksum.","command":"release-pack check <RPACK>","check":"","windows":".\\eax release-pack check <RPACK>","unix":"./eax.sh release-pack check <RPACK>"},{"title":"Install from it","say":"A new installation in an empty folder (<INSTALL>): the files copied, the images loaded, the settings made, EA Explorer started, the admin passwords shown. With nothing of EA Explorer on the machine yet, run the pack's own install.ps1 (Windows: -To <INSTALL>) or install.sh (Linux: --to <INSTALL> server) instead. Docker must be installed first.","command":"release-pack install <RPACK> --to <INSTALL>","check":"","windows":".\\eax release-pack install <RPACK> --to <INSTALL>","unix":"./eax.sh release-pack install <RPACK> --to <INSTALL>"},{"title":"Upgrade from it","say":"An installation one release behind the pack: checked, its images loaded, then the DR check, the upgrade and the smoke test, nothing downloaded. One pack is one release: two releases behind needs two packs, one after the other.","command":"upgrade --pack <RPACK>","check":"","windows":".\\eax upgrade --pack <RPACK>","unix":"./eax.sh upgrade --pack <RPACK>"},{"title":"Keep the packs","say":"Keep each release's pack: a DR copy and a rollback use the images of the release before, which stay in Docker.","command":"","check":"","windows":"","unix":""}]},{"id":"move","title":"Moving to a new machine","for":"A laptop to a server, or one server to another, nothing lost","doc":"guides/setup/move.md","windows_only":false,"params":[{"key":"PACK","label":"The folder for the DR pack","example":"D:/dr-packs","optional":false},{"key":"INSTALL","label":"The folder EA Explorer is put in on the new machine","example":"C:/EA-Explorer","optional":false}],"steps":[{"title":"A DR pack on the old machine","say":"Everything in one folder (<PACK>), checked; copy it to the new machine.","command":"dr-pack <PACK>","check":"","windows":".\\eax dr-pack <PACK>","unix":"./eax.sh dr-pack <PACK>"},{"title":"The new machine","say":"The new machine guide.","command":"","check":"","windows":"","unix":""},{"title":"Build from the pack","say":"On the new machine, from <PACK> into <INSTALL>.","command":"dr:eax-dr --pack <PACK> --install <INSTALL>","check":"","windows":".\\dr\\eax-dr.ps1 -Pack <PACK> -Install <INSTALL>","unix":"./dr/eax-dr.sh --pack <PACK> --install <INSTALL>"},{"title":"Point people at it","say":"The address moved; the old machine stopped.","command":"","check":"","windows":"","unix":""}]},{"id":"security","title":"Security hardening","for":"A checklist for a security review","doc":"guides/setup/security.md","windows_only":false,"params":[{"key":"ADDRESS","label":"An address or range to let in","example":"192.0.2.0/24","optional":false}],"steps":[{"title":"Certificate mode","say":"The services sign in with certificates.","command":"certs","check":"","windows":".\\eax certs","unix":"./eax.sh certs"},{"title":"Multi-factor sign-in","say":"System Admin > Security: admins or everyone.","command":"","check":"","windows":"","unix":""},{"title":"IP allow-listing","say":"System Admin > Security > Allowed addresses, or from the machine: <ADDRESS> let in to the site.","command":"allow add site <ADDRESS>","check":"","windows":".\\eax allow add site <ADDRESS>","unix":"./eax.sh allow add site <ADDRESS>"},{"title":"Secrets","say":"Every password's age; rotation every 90 days.","command":"secrets show","check":"","windows":".\\eax secrets show","unix":"./eax.sh secrets show"},{"title":"The front door's certificate","say":"The organisation's own (guide: certificates).","command":"","check":"","windows":"","unix":""},{"title":"The security test","say":"Scans and attacks.","command":"test security","check":"","windows":".\\eax test security","unix":"./eax.sh test security"}]},{"id":"forgotten","title":"A forgotten password or certificate","for":"Getting back in","doc":"guides/setup/forgotten.md","windows_only":false,"params":[{"key":"USER","label":"The administrator's user name","example":"eaadmin","optional":false}],"steps":[{"title":"A person's password","say":"Keycloak's Forgot password, or a Keycloak Admin sets one.","command":"","check":"","windows":"","unix":""},{"title":"An administrator locked out","say":"<USER> gets a temporary password, shown once (changed at the next sign-in).","command":"access reset-password <USER>","check":"","windows":".\\eax access reset-password <USER>","unix":"./eax.sh access reset-password <USER>"},{"title":"Keycloak is down","say":"The break-glass account (EAX_BREAK_GLASS_PASSWORD).","command":"","check":"","windows":"","unix":""},{"title":"A service's password","say":"eax secrets rotate <KEY> sets a new one everywhere it is used.","command":"secrets show","check":"","windows":".\\eax secrets show","unix":"./eax.sh secrets show"},{"title":"A certificate","say":"eax certs renew --force makes them all again.","command":"certs renew --force","check":"","windows":".\\eax certs renew --force","unix":"./eax.sh certs renew --force"},{"title":"Everything else","say":"On the machine, the database answers without a network login: eax psql.","command":"","check":"","windows":"","unix":""}]},{"id":"external-db","title":"Your own database server","for":"EA Explorer on a PostgreSQL server your DBA manages (R6.6.2)","doc":"guides/setup/external-db.md","windows_only":false,"params":[{"key":"DB_HOST","label":"Your database server's name","example":"db.example.org","optional":false},{"key":"DB_PORT","label":"Its port","example":"5432","optional":false}],"steps":[{"title":"Your DBA prepares the server","say":"deploy/external-db/prepare.sql: the databases, the logins, their rights.","command":"","check":"","windows":"","unix":""},{"title":"Point EA Explorer at it","say":"<DB_HOST>, port <DB_PORT>: tested before it is saved.","command":"setup external-db --host <DB_HOST> --port <DB_PORT>","check":"external_db","windows":".\\eax setup external-db --host <DB_HOST> --port <DB_PORT>","unix":"./eax.sh setup external-db --host <DB_HOST> --port <DB_PORT>"},{"title":"Start","say":"The db container passes connections through; nothing else changes.","command":"restart","check":"running","windows":".\\eax restart","unix":"./eax.sh restart"},{"title":"Backups still run","say":"EA Explorer's own backups, over the network; your DBA's on top.","command":"backup","check":"","windows":".\\eax backup","unix":"./eax.sh backup"}]},{"id":"dns","title":"Host names, DNS and DR","for":"The name people open EA Explorer at, its DNS records or a hosts file to try it, the certificate for it (your organisation's or your own for a test), and the DR site's name","doc":"guides/setup/dns.md","windows_only":false,"params":[{"key":"HOSTNAME","label":"The name people open EA Explorer at","example":"ea.example.org","optional":false},{"key":"IP","label":"The address of the machine EA Explorer runs on","example":"203.0.113.10","optional":false},{"key":"CERT_FILE","label":"The certificate file (PEM)","example":"C:/certs/ea.crt","optional":false},{"key":"KEY_FILE","label":"Its private key file (PEM, no password)","example":"C:/certs/ea.key","optional":false},{"key":"CHAIN_FILE","label":"The chain file (the issuers' certificates)","example":"C:/certs/chain.crt","optional":true},{"key":"DR_IP","label":"The DR site's address","example":"198.51.100.20","optional":false},{"key":"DR_HOSTNAME","label":"A name of the DR site's own, to try it before it takes over","example":"dr.ea.example.org","optional":false}],"steps":[{"title":"The names","say":"People open <HOSTNAME>; Reports is at reports.<HOSTNAME> and Documents at docs.<HOSTNAME>, so all three need to reach this machine (<IP>) and all three go on the certificate. A server's name has dots in it (localhost is for a laptop only): with localhost, signing in sends people's browsers to their own computer. For a test, a name ending in .test is never a real one (for example ea-explorer.test).","command":"","check":"","windows":"","unix":""},{"title":"DNS records","say":"At your DNS provider: an A record for <HOSTNAME> pointing at <IP>; reports.<HOSTNAME> and docs.<HOSTNAME> as CNAME records pointing at <HOSTNAME> (or A records pointing at <IP>). A name with nothing in front (example.org) can only have an A record. A short TTL (300 seconds) moves people quickly when the DR site takes over. Check from any computer: `nslookup <HOSTNAME>`, `nslookup reports.<HOSTNAME>` and `nslookup docs.<HOSTNAME>` each answer <IP>.","command":"","check":"","windows":"","unix":""},{"title":"Or a hosts file, to try it first","say":"No DNS needed: on each computer that opens EA Explorer, one line in its hosts file, `<IP> <HOSTNAME> reports.<HOSTNAME> docs.<HOSTNAME>` (127.0.0.1 on the machine EA Explorer runs on). Windows: Notepad run as administrator, C:\\Windows\\System32\\drivers\\etc\\hosts, then `ipconfig /flushdns`. Linux and macOS: /etc/hosts, with sudo. `ping <HOSTNAME>` answers from <IP>. Take the line out once DNS has the records.","command":"","check":"","windows":"","unix":""},{"title":"The firewall","say":"443 (HTTPS) open to the people who use it, and 80 (it only sends them on to HTTPS); everything else closed, Jenkins' 8088 too.","command":"","check":"","windows":"","unix":""},{"title":"The name in EA Explorer","say":"Written to the config file as EAX_HOSTNAME (a dated copy of the file first).","command":"hostname set <HOSTNAME>","check":"","windows":".\\eax hostname set <HOSTNAME>","unix":"./eax.sh hostname set <HOSTNAME>"},{"title":"Restart","say":"The name is used from the restart: sign-in, the links to Reports and Documents, the front door.","command":"restart","check":"running","windows":".\\eax restart","unix":"./eax.sh restart"},{"title":"Its addresses","say":"The three addresses people open.","command":"hostname","check":"","windows":".\\eax hostname","unix":"./eax.sh hostname"},{"title":"A certificate: your organisation's","say":"Make the private key and the request on this machine (OpenSSL comes with Git for Windows), send only the request (ea.csr) to your organisation or a certificate provider, and keep ea.key to yourself: `openssl req -new -newkey rsa:2048 -nodes -keyout ea.key -out ea.csr -subj \"/CN=<HOSTNAME>\" -addext \"subjectAltName=DNS:<HOSTNAME>,DNS:reports.<HOSTNAME>,DNS:docs.<HOSTNAME>\"`. You get back the certificate and the chain (the issuers' certificates). The Real certificates guide says more.","command":"","check":"","windows":"","unix":""},{"title":"Or your own, for a test","say":"A test authority of your own, then a certificate for the three names signed by it; in PowerShell, in a folder of its own: `openssl req -x509 -newkey rsa:2048 -nodes -days 825 -keyout ca.key -out ca.crt -subj \"/CN=EA Explorer test authority\"`, then `openssl req -new -newkey rsa:2048 -nodes -keyout ea.key -out ea.csr -subj \"/CN=<HOSTNAME>\"`, then `Set-Content san.txt \"subjectAltName=DNS:<HOSTNAME>,DNS:reports.<HOSTNAME>,DNS:docs.<HOSTNAME>\"` and `Add-Content san.txt \"extendedKeyUsage=serverAuth\"`, then `openssl x509 -req -in ea.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 397 -extfile san.txt -out ea.crt`. The certificate is ea.crt, its key ea.key, the chain ca.crt. Each computer that opens it trusts the authority once: `Import-Certificate -FilePath ca.crt -CertStoreLocation Cert:\\CurrentUser\\Root` (Windows asks you to confirm; Firefox has its own list: Settings > Certificates > Import). ca.key signs anything for those computers: keep it safe and delete it when the test is over.","command":"","check":"","windows":"","unix":""},{"title":"Put it in","say":"Checked against the name first, then used at once: no restart, nobody signed out, the one before kept. Or upload it on System Admin > Secrets > Front door certificate.","command":"certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>","check":"","windows":".\\eax certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>","unix":"./eax.sh certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>"},{"title":"Check it","say":"The names it covers (all three), who issued it and until when. certs front undo puts the one before back.","command":"certs front","check":"","windows":".\\eax certs front","unix":"./eax.sh certs front"},{"title":"Open it","say":"From another computer: https://<HOSTNAME> opens with no warning; signing in stays on <HOSTNAME>; Reports and Documents open from the menu on reports.<HOSTNAME> and docs.<HOSTNAME>.","command":"","check":"","windows":"","unix":""},{"title":"The DR site: the same name","say":"On the DR site (<DR_IP>), the same name and the same certificate: there, eax hostname set <HOSTNAME>, eax restart and the certificate put in as above. Nothing in DNS points at it until it takes over, so people never reach it by mistake.","command":"","check":"","windows":"","unix":""},{"title":"Trying the DR site under a name of its own","say":"To open the DR site before it takes over: <DR_HOSTNAME>, reports.<DR_HOSTNAME> and docs.<DR_HOSTNAME> pointing at <DR_IP> (DNS records, or a hosts file line as above), a certificate covering those three, and on the DR site eax hostname set <DR_HOSTNAME>, then eax restart. Before it takes over, give it the real name back: eax hostname set <HOSTNAME>, eax restart, and the real name's certificate.","command":"","check":"","windows":"","unix":""},{"title":"Taking over","say":"Point <HOSTNAME> at the DR site: its A record changed to <DR_IP> (reports and docs follow, being CNAMEs), or with hosts files the address in the line changed on each computer. People's bookmarks keep working; they sign in again. The rest (stopping the pairing, the checks): the Switching to DR and back guide.","command":"","check":"","windows":"","unix":""},{"title":"Back to the primary","say":"The A record back to <IP> once the primary has everything again (Switching to DR and back).","command":"","check":"","windows":"","unix":""}]},{"id":"certificates","title":"Real certificates","for":"The front door's certificate: your organisation's, uploaded","doc":"guides/setup/certificates.md","windows_only":false,"params":[{"key":"HOSTNAME","label":"The name people open EA Explorer at","example":"ea.example.org","optional":false},{"key":"CERT_FILE","label":"The certificate file (PEM)","example":"C:/certs/ea.crt","optional":false},{"key":"KEY_FILE","label":"Its private key file (PEM, no password)","example":"C:/certs/ea.key","optional":false},{"key":"CHAIN_FILE","label":"The chain file (the issuers' certificates)","example":"C:/certs/chain.crt","optional":true}],"steps":[{"title":"Ask for one","say":"Covering <HOSTNAME>, reports.<HOSTNAME> and docs.<HOSTNAME>; with its private key (no password) and the chain.","command":"","check":"","windows":"","unix":""},{"title":"Put it in","say":"From files on this machine (or upload it on System Admin > Secrets > Front door certificate): checked, used at once, no restart, the one before kept.","command":"certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>","check":"","windows":".\\eax certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>","unix":"./eax.sh certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>"},{"title":"Check it","say":"The names it covers, who issued it, when it ends; undo puts the one before back.","command":"certs front","check":"","windows":".\\eax certs front","unix":"./eax.sh certs front"},{"title":"Expiry","say":"Alerts 30 days before and on the day.","command":"","check":"","windows":"","unix":""},{"title":"Laptops trust your authority","say":"Company laptops trust your organisation's authority already, or IT adds it.","command":"","check":"","windows":"","unix":""}]},{"id":"jenkins","title":"Jenkins","for":"A pipeline per eax command and DR tool, a click away (R6.6-J1)","doc":"guides/setup/jenkins.md","windows_only":false,"params":[],"steps":[{"title":"Start it","say":"Its own stack, the agent on this machine, the pipelines written.","command":"jenkins up","check":"","windows":".\\eax jenkins up","unix":"./eax.sh jenkins up"},{"title":"Sign in","say":"With EA Explorer (Super or IT Admin), or Jenkins' own account when Keycloak is down.","command":"jenkins status","check":"","windows":".\\eax jenkins status","unix":"./eax.sh jenkins status"},{"title":"Run a pipeline","say":"eax > a command > Build with parameters; those that change everything ask for the installation's name.","command":"","check":"","windows":"","unix":""}]},{"id":"db-checks","title":"Database checks","for":"Integrity and recent records, weekly and after restores (R6.6.1)","doc":"guides/setup/db-checks.md","windows_only":false,"params":[],"steps":[{"title":"Check now","say":"Every database: indexes, tables, constraints, sequences, the newest records.","command":"db integrity","check":"","windows":".\\eax db integrity","unix":"./eax.sh db integrity"},{"title":"Safe fixes","say":"Made by themselves after a backup; the admins are told.","command":"","check":"","windows":"","unix":""},{"title":"Orphan rows","say":"Database maintenance > Integrity > Preview the repair (Super Admins).","command":"","check":"","windows":"","unix":""}]}];
// the application's themes and this page's videos (D1169), put in by tools/deploy_repo.py: [[slug, name]] and
// [{title, id}] (the videos live on YouTube and play here, embedded, once their play button is pressed)
const THEMES = [["standard", "Standard (light)"], ["dark", "Dark"], ["high-contrast", "High contrast"], ["corporate", "Corporate (muted)"], ["blue", "Blue"], ["red", "Red"], ["green", "Green"], ["teal", "Teal"], ["purple", "Purple"], ["orange", "Orange"], ["rose", "Rose"], ["indigo", "Indigo"], ["gold", "Gold"], ["graphite", "Graphite"], ["navy", "Navy"], ["sand", "Sand"]], VIDEOS = [{"title": "EA Explorer in two minutes", "id": "LA_mnN-Repo"}, {"title": "Install guide", "id": "bVwY2AbMoJc"}, {"title": "Upgrade guide", "id": "NA0KI3x5Aeg"}, {"title": "Disaster recovery guide", "id": "P461M7EV96k"}, {"title": "EAX command guide", "id": "qPKjkMzmhn8"}, {"title": "Jenkins guide", "id": "yEWymXVKeA0"}];
(function themesAndVideos() {
  try { themesAndVideosNow(); } catch (e) { /* the theme picker and the videos are extras: the page works without them */ }
})();
function themesAndVideosNow() {
  const root = document.documentElement, pick = document.getElementById("theme-pick");
  if (!root || typeof root.setAttribute !== "function") return;
  let saved = "";
  try { saved = window.localStorage.getItem("eax-site-theme") || ""; } catch (e) { saved = ""; }
  if (!THEMES.some((t) => t[0] === saved)) saved = "";
  if (saved) root.setAttribute("data-theme", saved);
  if (pick && typeof pick.appendChild === "function") {
    THEMES.forEach((t) => { const o = document.createElement("option"); o.value = t[0]; o.textContent = t[1]; pick.appendChild(o); });
    pick.value = saved;
    pick.addEventListener("change", () => {
      if (pick.value) root.setAttribute("data-theme", pick.value); else root.removeAttribute("data-theme");
      try { if (pick.value) window.localStorage.setItem("eax-site-theme", pick.value); else window.localStorage.removeItem("eax-site-theme"); }
      catch (e) { /* no storage here: the theme lasts for this page only */ }
    });
  }
  const box = document.getElementById("watch");
  if (!box || typeof box.appendChild !== "function") return;
  VIDEOS.forEach((v) => {
    if (!/^[A-Za-z0-9_-]{11}$/.test(v.id)) return;
    const fig = document.createElement("figure"), b = document.createElement("button"), cap = document.createElement("figcaption");
    b.type = "button"; b.className = "play"; b.setAttribute("aria-label", "Play the video: " + v.title);
    const icon = document.createElement("span"); icon.className = "icon"; icon.textContent = "\u25B6";
    const t = document.createElement("span"); t.textContent = v.title;
    b.appendChild(icon); b.appendChild(t);
    const a = document.createElement("a"); a.href = "https://www.youtube.com/watch?v=" + v.id; a.target = "_blank"; a.rel = "noopener";
    a.textContent = "Watch on YouTube \u2197"; cap.appendChild(a);
    b.addEventListener("click", () => {
      if (location.protocol === "file:") { window.open(a.href, "_blank", "noopener"); return; }   // YouTube will not play in a file
      const f = document.createElement("iframe"), frame = document.createElement("div");
      f.src = "https://www.youtube-nocookie.com/embed/" + v.id + "?autoplay=1&rel=0"; f.title = v.title;
      f.setAttribute("allow", "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share");
      f.setAttribute("allowfullscreen", ""); f.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
      frame.className = "frame"; frame.appendChild(f); b.replaceWith(frame);
    });
    fig.appendChild(b); fig.appendChild(cap); box.appendChild(fig);
  });
}
// inside EA Explorer (System admin > Tools > Setup shows this same page, D1028) a link to another site opens in a new tab:
// GitHub and the website refuse to be shown inside another page
const EMBEDDED = (() => { try { return window.self !== window.top; } catch (e) { return true; } })();
// EA Explorer's own copy (services/web/public/deploy/, D1028): its pages may reach only EA Explorer (connect-src 'self'),
// so it never asks GitHub; it offers the release it came with and its own basic install (D1030)
const IN_APP = true; /*IN_APP*/
if (EMBEDDED) {
  document.addEventListener("click", (e) => {
    const a = e.target && e.target.closest ? e.target.closest("a[href^='http']") : null;
    if (a) { e.preventDefault(); window.open(a.href, "_blank", "noopener"); }
  });
}

// ---------------------------------------------------------------- the releases (D982, D986)
// The published releases, read from GitHub in the browser (nothing else is sent anywhere). The newest is shown at the
// top and picked by default; any release from 14.8.0 on can be installed (older ones cannot be upgraded, D982). Until
// GitHub answers (or when it cannot be reached), the release this page came with is the only one offered.
const FLOOR = "14.8.0";
let RELEASES = [VERSION], RELEASES_FROM = "this page";
const vparts = (v) => { const m = /^v?(\d+)\.(\d+)\.(\d+)$/.exec(String(v || "").trim()); return m ? m.slice(1).map(Number) : null; };
const vcmp = (a, b) => { const x = vparts(a) || [0, 0, 0], y = vparts(b) || [0, 0, 0]; for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] - y[i]; return 0; };
const latest = () => RELEASES[0];
const pickedVersion = () => (RELEASES.includes(A.version) ? A.version : latest());
// the one release an installation at v may upgrade to: the next published one (one release at a time, D982)
function nextAfter(v) { const up = RELEASES.filter((r) => vparts(v) && vcmp(r, v) > 0); return up.length ? up[up.length - 1] : ""; }
function showLatest() {
  const el = document.getElementById("latest");
  if (el) el.innerHTML = `The newest release: <b>${esc(latest())}</b>` + (RELEASES_FROM === "github"
    ? ` (${RELEASES.length} release${RELEASES.length === 1 ? "" : "s"} from ${FLOOR} on can be installed; <a href="${CODE_REPO}/releases">release notes</a>)`
    : RELEASES_FROM === "in-app" ? ` (inside EA Explorer only this one is offered; <a href="${DEPLOY_REPO}">the deploy repository's page</a> lists every release)`
    : ` (the releases on GitHub could not be read just now: only this one is offered)`);
}
async function loadReleases() {
  if (IN_APP) { RELEASES_FROM = "in-app"; showLatest(); render(); return; }
  try {
    const m = /github\.com\/([^/]+)\/([^/#?]+)/.exec(CODE_REPO);
    const res = await fetch(`https://api.github.com/repos/${m[1]}/${m[2].replace(/\.git$/, "")}/releases?per_page=100`);
    if (!res.ok) throw new Error(String(res.status));
    const got = (await res.json()).filter((x) => !x.draft && !x.prerelease).map((x) => String(x.tag_name).replace(/^v/, ""))
      .filter((v) => vparts(v) && vcmp(v, FLOOR) >= 0).sort((a, b) => vcmp(b, a));
    if (got.length) { RELEASES = got; RELEASES_FROM = "github"; }
  } catch (e) { RELEASES_FROM = "this page"; }
  if (!RELEASES.includes(A.version)) A.version = latest();
  showLatest(); render();
}

// ---------------------------------------------------------------- the answers, shared by every tab
const A = { where: "local", from_os: "linux", server_os: "ubuntu", ssh_host: "", ssh_user: "ubuntu", ssh_port: "22",
  ssh_key: "~/.ssh/id_ed25519", folder: "", version: VERSION, runner: "eax", tool: "eax",
  jenkins_url: "http://127.0.0.1:8088", jenkins_user: "admin",
  kind: "server", hostname: "", http_port: "80", https_port: "443", install_docker: "yes",
  data_root: "", db_dir: "", docs_dir: "", logs_dir: "", backup_dir: "", import_dir: "", export_dir: "",
  auth: "password", passwords: "generated", save_logins: "screen", logins_which: "admins", logins_file: "",
  db: "containers", db_host: "", db_port: "5432", db_admin: "eax_admin",
  reports: "on", documents: "on", library: "on", drawio: "on", jenkins: "yes",
  cloud_name: "ea-explorer", region: "", size: "", cloud_db: "no", ssh_pub: "~/.ssh/id_ed25519.pub",
  test: "smoke", backup_kind: "infrastructure", backup_tag: "manual", model: "", project: "", copy_to: "",
  dr_folder: "", temp_folder: "", drill_smoke: "yes", up_from: "", up_dr_test: "smoke", up_test: "smoke", pack_folder: "", pack_from: "",
  restore_kind: "infrastructure", restore_name: "latest", restore_what: "full", restore_file: "", restore_mode: "new",
  new_name: "", installation: "",
  cloud_kind: "aws", cloud_domain: "", cloud_region: "", cloud_size: "small", cloud_jenkins: "yes", cloud_task: "deploy", cloud_test: "smoke",
  admin_task: "status", admin_user: "", console_task: "status", service: "api", shell_kind: "container", jenkins_task: "open" };

const isWin = () => A.from_os === "windows";
const remote = () => A.where !== "local";
const cloud = () => ["aws", "azure", "do"].includes(A.where);
const serverWin = () => A.where === "local" && isWin();          // the machine EA Explorer runs on is Windows
const defFolder = () => serverWin() ? "C:\\EA-Explorer" : (remote() ? "/opt/ea-explorer" : "~/ea-explorer");
const folder = () => A.folder || defFolder();
// an example path in the style of the machine EA Explorer runs on; Windows: both styles, both work
const ex = (linux, win) => serverWin() ? `<code>${win}</code> or <code>${win.replace(/\\/g, "/")}</code>` : `<code>${linux}</code>`;
const base = () => A.data_root || (serverWin() ? "" : (A.kind === "server" ? "/srv/eax" : ""));
const sub = (name) => base() ? base() + (serverWin() ? "\\" : "/") + name : "";

// ---------------------------------------------------------------- the questions
const F = {
  where: { label: "Where is EA Explorer (or where will it be)?", type: "choice",
    // AWS, Azure and DigitalOcean as a new VM are off (owner, 28 Nov 2026: no VMs); native containers come in Release 14.10 (D991)
    choices: [["local", "This machine"], ["ssh", "A remote server (over SSH)"]],
    hint: "In AWS or Azure: a server you already have there, over SSH; or natively in their container services (ECS on Fargate, Azure Container Apps) with the AWS and Azure tile." },
  from_os: { label: "Which operating system will run the script?", type: "choice", hint: "The computer you are at now. Windows gets a PowerShell script (.ps1); Linux and macOS a bash script (.sh).",
    choices: [["linux", "Linux"], ["mac", "macOS"], ["windows", "Windows"]] },
  server_os: { label: "The server's operating system", type: "choice", show: () => remote() || !isWin(),
    choices: [["ubuntu", "Ubuntu"], ["debian", "Debian"], ["rhel", "RHEL / Rocky / Alma"], ["amazon", "Amazon Linux"], ["mac", "macOS"]] },
  ssh_host: { label: "The server's DNS name", type: "text", show: () => A.where === "ssh", placeholder: "ea-server.example.org",
    hint: "Its name in DNS, not an IP address: EA Explorer always goes by DNS (D1346). For a new cloud server the script finds it." },
  ssh_user: { label: "The user to sign in as over SSH", type: "text", show: remote, hint: "One that may use Docker (in the docker group) or sudo." },
  ssh_port: { label: "SSH port", type: "text", show: remote },
  ssh_key: { label: "Your SSH private key file (its path on this computer)", type: "text", show: remote,
    hint: () => "Only the path goes in the script, never the key. " + (isWin() ? "Windows: <code>C:\\Users\\you\\.ssh\\id_ed25519</code> or <code>C:/Users/you/.ssh/id_ed25519</code>." : "e.g. <code>~/.ssh/id_ed25519</code>.") },
  folder: { label: "EA Explorer's folder", type: "text", placeholder: () => defFolder(),
    hint: () => "Where the deploy repository is (or will be) on the machine, e.g. " + ex("/opt/ea-explorer", "C:\\EA-Explorer") + "." },
  version: { label: "Which release", type: "choice",
    get choices() { return RELEASES.map((v, i) => [v, v + (i === 0 ? " (the newest)" : "")]); },
    hint: () => `The newest is picked. Any release from ${FLOOR} on can be installed; it is then upgraded one release at a time (the Upgrade tile).` },
  runner: { label: "Run it with", type: "choice", hint: "eax runs in its own container (Linux, macOS; on Windows .\\eax.cmd); Jenkins starts the same command as a pipeline and keeps a history of every run.",
    choices: [["eax", "eax (in its container)"], ["jenkins", "Jenkins (its pipeline)"]] },
  jenkins_url: { label: "Jenkins' address, as the machine sees it", type: "text", show: () => A.runner === "jenkins" },
  jenkins_user: { label: "Your Jenkins user", type: "text", show: () => A.runner === "jenkins", hint: "The script asks for your Jenkins API token when it runs (never stored)." },

  kind: { label: "What kind of installation?", type: "choice",
    choices: [["laptop", "Laptop: one person or a demo (simple passwords, sample data)"], ["server", "Server: a team (strong passwords, HTTPS)"]] },
  hostname: { label: "The address people will open", type: "text", show: () => A.kind === "server", hint: "A name, not an IP address: EA Explorer is at https://&lt;name&gt;, Reports at https://reports.&lt;name&gt; and Documents at https://docs.&lt;name&gt;, so all three need DNS records pointing at the server, and the certificate covers all three. An IP address cannot carry reports. and docs. in front. A test server with only an IP: use a free wildcard name such as <code>203-0-113-10.sslip.io</code> for 203.0.113.10 (all three work with no DNS set up). For real use, your own domain, e.g. <code>ea.example.org</code>." },
  http_port: { label: "HTTP port", type: "text" }, https_port: { label: "HTTPS port", type: "text" },
  install_docker: { label: "Install Docker when it is missing (Linux)?", type: "choice", show: () => A.server_os !== "mac" && !serverWin(),
    choices: [["yes", "Yes (Docker's own installer)"], ["no", "No: stop and say so"]] },

  mounts_note: { type: "note", text: () => `<b>Where the data goes.</b> Give one <b>base folder</b> on the machine's own disk; each kind of
      data gets its own folder under it by itself. Give a folder only for what you want somewhere else (a network share for the
      documents, the logs or the backups, say). An empty box means: under the base folder.
      <table>
      <tr><td><b>Databases</b></td><td>the machine's own disk <b>only</b>: never a NAS, NFS or SMB share (PostgreSQL can lose data on one). The script stops if it is one.</td></tr>
      <tr><td>Base folder</td><td>the machine's own disk.</td></tr>
      <tr><td>Documents, logs, backups, imports, exports</td><td>the local disk or a mounted share, as you choose.</td></tr>
      </table>
      ${serverWin() ? "Windows paths can be written either way: <code>D:\\EA-Explorer\\data</code> or <code>D:/EA-Explorer/data</code> (the script stores them with /, which Docker reads). A share: <code>\\\\nas\\eax\\documents</code> or <code>//nas/eax/documents</code>. Leave the databases empty on Windows: they stay in Docker's own volume, as PostgreSQL cannot run on a Windows folder." : "These are paths on the server, Linux style: <code>/srv/eax</code>, <code>/mnt/nas/eax-documents</code>. Mount a share on the server first (in /etc/fstab), then give its path."}` },
  data_root: { label: "Base folder (the machine's own disk)", type: "text", placeholder: () => serverWin() ? "D:\\EA-Explorer\\data" : (A.kind === "server" ? "/srv/eax" : ""),
    hint: () => (A.kind === "laptop" ? "Empty on a laptop: Docker's own volumes. " : "") + "e.g. " + ex("/srv/eax", "D:\\EA-Explorer\\data") + ". Under it: databases, documents, logs, backups, imports, exports, certificates, reports." },
  db_dir: { label: "Databases (the machine's own disk only, never a NAS)", type: "text", placeholder: () => serverWin() ? "(Docker's own volume)" : (sub("databases") || "(Docker's own volume)"),
    hint: () => serverWin() ? "Leave it empty on Windows (Docker's own volume)." : "Empty: <code>&lt;base&gt;/databases</code>. Or another local disk, e.g. <code>/data/eax-db</code> (an SSD mounted on the machine)." },
  docs_dir: { label: "Documents (the documents' files)", type: "text", placeholder: () => sub("documents"),
    hint: () => "Empty: under the base folder. A share is fine, e.g. " + ex("/mnt/nas/eax-documents", "\\\\nas\\eax\\documents") + "." },
  logs_dir: { label: "Logs (every container's daily log)", type: "text", placeholder: () => sub("logs"),
    hint: () => "Empty: under the base folder. e.g. " + ex("/var/log/eax", "D:\\EA-Explorer\\logs") + "." },
  backup_dir: { label: "Backups", type: "text", placeholder: () => sub("backups"),
    hint: () => "Empty: under the base folder. Best off the machine: a share or a cloud file share mounted on it, e.g. " + ex("/mnt/backup/eax", "\\\\nas\\backups\\eax") + "." },
  import_dir: { label: "Imports (files to load)", type: "text", placeholder: () => sub("imports"), hint: () => "Empty: under the base folder. e.g. " + ex("/mnt/nas/eax-imports", "D:\\EA-Explorer\\imports") + "." },
  export_dir: { label: "Exports (files written out)", type: "text", placeholder: () => sub("exports"), hint: () => "Empty: under the base folder. e.g. " + ex("/mnt/nas/eax-exports", "D:\\EA-Explorer\\exports") + "." },

  auth: { label: "How the services sign in to each other", type: "choice",
    choices: [["password", "Password mode"], ["certificate", "Key mode (certificates)"]] },
  passwords: { label: "The Super Admin's password", type: "choice",
    choices: [["generated", "Made strong and random"], ["set", "Typed by me when the script runs"]] },
  save_logins: { label: "At the end, the passwords", type: "choice", hint: "The file is made readable by you only. Put the passwords in your password manager, then delete the file.",
    choices: [["screen", "Shown on the screen"], ["file", "Shown, and downloaded to a file on this computer"]] },
  logins_which: { label: "Which passwords", type: "choice", show: () => A.save_logins === "file" || (tab.id === "admin" && ["logins", "logins-file"].includes(A.admin_task)),
    choices: [["admins", "The admin accounts (Super Admin, Keycloak, break-glass, Jenkins)"], ["all", "Every login"]] },
  logins_file: { label: "The file, on this computer", type: "text", show: () => (tab.id === "new" && A.save_logins === "file") || (tab.id === "admin" && A.admin_task === "logins-file"),
    placeholder: () => isWin() ? "C:\\Users\\you\\Documents\\ea-explorer-logins.txt" : "~/ea-explorer-logins.txt" },
  db: { label: "The database", type: "choice", hint: "Several database servers (for performance) come in a later release.",
    choices: [["containers", "In the containers (simplest)"], ["existing", "An existing PostgreSQL server"], ["rds", "AWS RDS for PostgreSQL"], ["azuredb", "Azure Database for PostgreSQL"], ["dodb", "DigitalOcean Managed PostgreSQL"]] },
  db_host: { label: "The database server's address", type: "text", show: () => A.db !== "containers" && !(A.cloud_db === "yes" && cloud()) },
  db_port: { label: "Its port", type: "text", show: () => A.db !== "containers" },
  db_admin: { label: "The admin login EA Explorer uses there", type: "text", show: () => A.db !== "containers", hint: "Your DBA makes it once with deploy/external-db/prepare.sql (the script says how)." },
  reports: { label: "Reports (Superset)", type: "choice", choices: [["on", "On"], ["off", "Off"]] },
  documents: { label: "Documents (Mayan)", type: "choice", choices: [["on", "On"], ["off", "Off"]] },
  library: { label: "The Enterprise library", type: "choice", choices: [["on", "On"], ["off", "Off"]] },
  drawio: { label: "draw.io (drawn views)", type: "choice", choices: [["on", "On"], ["off", "Off"]] },
  jenkins: { label: "Jenkins (every eax command from a browser, with a history)", type: "choice", choices: [["yes", "Yes (part of the installation)"], ["no", "Not now"]] },
  cloud_name: { label: "A name for the new server", type: "text", show: cloud },
  region: { label: "Region", type: "text", show: cloud, placeholder: () => ({ aws: "eu-west-1", azure: "southafricanorth", do: "lon1" })[A.where] || "" },
  size: { label: "Size", type: "text", show: cloud, placeholder: () => ({ aws: "t3.xlarge", azure: "Standard_D4s_v5", do: "s-4vcpu-16gb" })[A.where] || "", hint: "16 GB of memory or more." },
  ssh_pub: { label: "Your SSH public key file (put on the new server)", type: "text", show: cloud },
  cloud_db: { label: "Also make a managed PostgreSQL in the same cloud?", type: "choice", show: cloud, choices: [["no", "No: the database in the containers"], ["yes", "Yes"]] },

  test: { label: "Which test?", type: "choice",
    choices: [["smoke", "Smoke (minutes)"], ["full", "Full: everything, with backups and DR (hours)"], ["backup-cases", "Backup and restore cases"], ["backup-restore", "Whole-installation backup and restore (locks people out)"], ["commands", "Every safe eax command"]] },
  backup_kind: { label: "What to back up", type: "choice",
    choices: [["infrastructure", "The whole installation (infrastructure)"], ["application", "Every model and project (application)"], ["model", "One model"], ["project", "One project"]] },
  backup_tag: { label: "A tag, to find it by", type: "text" },
  model: { label: "The model's name", type: "text", show: () => (tab.id === "backup" && A.backup_kind === "model") || (tab.id === "restore" && A.restore_kind === "model") },
  project: { label: "The project's name", type: "text", show: () => (tab.id === "backup" && A.backup_kind === "project") || (tab.id === "restore" && A.restore_kind === "project") },
  copy_to: { label: "Copy it off the machine, to (optional)", type: "text",
    hint: () => "A folder on this computer (fetched over SSH), e.g. " + (isWin() ? "<code>D:\\ea-backups</code>" : "<code>~/ea-backups</code>") + ", or <code>user@host:/path</code>. Empty: it stays on the machine." },
  dr_folder: { label: "A new, empty folder for the DR copy", type: "text", placeholder: () => remote() ? "/srv/ea-dr/drill" : "~/ea-dr/drill" },
  temp_folder: { label: "A temporary folder", type: "text", placeholder: () => remote() ? "/srv/ea-dr/temp" : "~/ea-dr/temp" },
  up_from: { label: "Which version is the installation now?", type: "text", placeholder: () => RELEASES[1] || FLOOR,
    hint: () => upgradeSays(A.up_from) + " As eax status or the About page shows it; the script checks it against what the installation reports and stops if they differ." },
  // AWS and Azure as native containers (Release 14.10, D995): the questions of the AWS and Azure tile
  cloud_kind: { label: "Which cloud?", type: "choice", choices: [["aws", "AWS (ECS on Fargate, RDS, EFS)"], ["azure", "Azure (Container Apps, PostgreSQL flexible server, Azure Files)"]],
    hint: "The same containers as on a server. Terraform makes everything; you need Terraform and the cloud's own command line (aws or az) on this computer, signed in." },
  cloud_task: { label: "What to do", type: "choice", choices: [["deploy", "Deploy (a new installation, or bring it up to date)"], ["dns", "Show the DNS records to add"],
    ["status", "Status: what runs"], ["test", "Test it (from here over the address, then the self-test in the cloud)"], ["backup", "Back up (a database snapshot and EA Explorer's own backup)"],
    ["upgrade", "Upgrade one release up"], ["teardown", "Remove everything"]] },
  cloud_domain: { label: "The address people will open", type: "text", placeholder: "eaexplorer.example.com",
    hint: "A name in a domain of yours. The script prints the DNS records to add (it, reports., docs. and jenkins. under it); the certificate is the cloud's own." },
  cloud_region: { label: "Region", type: "text", placeholder: () => A.cloud_kind === "aws" ? "eu-west-1" : "southafricanorth", show: () => A.cloud_task === "deploy" },
  cloud_size: { label: "Size", type: "choice", show: () => A.cloud_task === "deploy", choices: [["small", "Small (a team)"], ["medium", "Medium"], ["large", "Large"]],
    hint: "Each container's CPU and memory; the database's size is set in guides/cloud.md." },
  cloud_jenkins: { label: "Jenkins too (at jenkins.<your address>)?", type: "choice", show: () => A.cloud_task === "deploy", choices: [["yes", "Yes"], ["no", "No"]] },
  cloud_test: { label: "Which test?", type: "choice", show: () => A.cloud_task === "test", choices: [["smoke", "Smoke (minutes)"], ["full", "Full (an hour or more)"]] },
  up_dr_test: { label: "Which test on the DR copy, before anything changes?", type: "choice",
    choices: [["smoke", "Smoke (about ten minutes)"], ["full", "Full (hours)"]] },
  up_test: { label: "Which test on the upgraded installation?", type: "choice",
    choices: [["smoke", "Smoke (about ten minutes)"], ["full", "Full (hours)"]] },
  drill_smoke: { label: "Run the smoke test on the DR copy?", type: "choice", choices: [["yes", "Yes"], ["no", "No"]] },
  pack_folder: { label: "Where the DR pack is written (on the machine; new or empty, outside EA Explorer's folder)", type: "text", placeholder: () => "/srv/ea-dr-pack-" + new Date().toISOString().slice(0, 10) },
  pack_from: { label: "Where the DR pack is now", type: "text", hint: () => "A folder on this computer (copied to the new machine over SSH), e.g. " + (isWin() ? "<code>D:\\ea-dr-pack</code>" : "<code>~/ea-dr-pack</code>") + "." },
  restore_kind: { label: "What to restore", type: "choice",
    choices: [["infrastructure", "The whole installation"], ["application", "Every model and project (an application backup)"], ["model", "One model"], ["project", "One project"]] },
  restore_name: { label: "Which backup", type: "text", hint: "Its name, its tag, or latest. eax backups lists them." },
  restore_what: { label: "Restore what", type: "choice", show: () => A.restore_kind === "infrastructure",
    choices: [["full", "Everything"], ["app+data", "The settings, the databases and the documents"], ["db", "The databases"], ["files", "The document files"], ["app", "The settings file"]] },
  restore_file: { label: "The backup file", type: "text", show: () => ["model", "project"].includes(A.restore_kind), hint: "eax backups and eax check-backup <run> list the files." },
  restore_mode: { label: "Restore it", type: "choice", show: () => ["model", "project"].includes(A.restore_kind), choices: [["new", "As a new one (the original stays)"], ["over", "Over itself (it goes back to the backup)"]] },
  new_name: { label: "The new one's name", type: "text", show: () => ["model", "project"].includes(A.restore_kind) && A.restore_mode === "new" },
  installation: { label: "The installation's name (Jenkins asks it to confirm a restore)", type: "text", show: () => A.runner === "jenkins" },

  admin_task: { label: "What to do", type: "choice", choices: ADMIN_TASKS().map((t) => [t[0], t[1]]) },
  admin_user: { label: "The person's user name", type: "text", show: () => ["reset-password", "unlock", "mfa-off"].includes(A.admin_task) },
  console_task: { label: "What to do", type: "choice", choices: CONSOLE_TASKS().map((t) => [t[0], t[1]]) },
  service: { label: "The container (its service name)", type: "choice", show: () => ["logs", "restart-one", "exec", "inspect"].includes(A.console_task),
    choices: ["api", "web", "proxy", "db", "keycloak", "jobs", "library", "views", "ops", "reports", "dms", "drawio", "backup"].map((s) => [s, s]) },
  shell_kind: { label: "Which shell", type: "choice",
    choices: [["container", "Log into eax's container (eax on the path: eax status, eax logins ...)"], ["folder", "A shell on the machine, in EA Explorer's folder (docker and git)"], ["api", "Inside the api container (for support)"], ["psql", "The database (psql)"]] },
  jenkins_task: { label: "What to do", type: "choice",
    choices: [["open", "Start Jenkins if it is not running, and open it here"], ["start", "Start Jenkins and its agent"], ["status", "Is it running? Its address"], ["pipelines", "Write the pipelines again (after an update)"], ["stop", "Stop Jenkins (its history is kept)"]] },
};

function ADMIN_TASKS() {
  return [   // [id, label, eax words, what it does]
    ["status", "Status: is everything up?", "status", "Everything's state, and what is wrong"],
    ["problems", "Only the problems", "status problems", "What needs attention"],
    ["url", "The addresses", "url", "Where people open it"],
    ["logins", "See the passwords (on the screen)", "logins", "The passwords, shown here only"],
    ["logins-file", "Download the passwords to a file", "logins", "The passwords, saved to a file on this computer (readable by you only)"],
    ["backups", "List the backups", "backups", "Every backup, newest first"],
    ["backup-now", "Take a backup now", "backup manual", "An infrastructure backup, then its check"],
    ["reset-password", "Reset someone's password", "access reset-password", "A temporary password for them, shown once"],
    ["unlock", "Unlock someone", "access unlock", "After too many wrong passwords"],
    ["mfa-off", "Turn off someone's second factor", "access mfa-off", "When they lost their phone"],
    ["admins", "Who are the admins", "access admins", "Every account with an admin role"],
    ["services", "Which parts are on", "services", "Reports, documents, draw.io, the library, ..."],
    ["restart", "Restart everything", "restart --wait-all", "Every container restarted; nothing lost"],
    ["maintenance-on", "Maintenance page on", "maintenance on", "People see a 'back soon' page"],
    ["maintenance-off", "Maintenance page off", "maintenance off", "People are let back in"],
    ["certs", "Check the certificate", "certs check", "When it runs out"],
    ["update", "Upgrade to the next release", "", "The DR check, the upgrade to the next release, a test (the Upgrade tile has the questions)"],
    ["diag", "A report for support", "diag", "Versions, containers, logs, the masked settings"],
  ];
}
function CONSOLE_TASKS() {
  return [   // [id, label, what it does]
    ["status", "The containers and how they are", "Each container, whether it is healthy, its memory and CPU now"],
    ["logs", "Follow one container's log", "The last 200 lines, then new ones as they come (Ctrl+C stops)"],
    ["restart-one", "Restart one container", "Only that one; the others keep running"],
    ["exec", "A shell inside one container", "For looking around (exit leaves)"],
    ["inspect", "One container in detail", "Its image, start time, restarts, health and mounts"],
    ["disk", "Disk space", "The machine's disks and what Docker uses"],
    ["stop-all", "Stop everything", "Every container stopped; the data kept"],
    ["start-all", "Start everything", "eax up: checks the folders, then starts and waits"],
    ["prune", "Free space: unused images", "Old image versions no container uses (nothing running is touched)"],
    ["events", "Watch what Docker does", "Containers starting, stopping, dying, as it happens (Ctrl+C stops)"],
  ];
}

// the front page: a tile for each kind of work; a tile with several wizards asks which first
const TILES = [
  { id: "managed", title: "Managed installation and services", tag: "We run it for you", web: true, blurb: "Rather not run it yourself? EA Explorer installed on your servers or your cloud, or hosted for you, and looked after: backups, DR, upgrades and monitoring.", tabs: ["managed"] },
  { id: "basic", guides: ["laptop", "new-machine"], title: "Basic install", tag: "Start here", blurb: "EA Explorer on this computer, no questions: everything installed and started, the passwords shown and your browser opened. Tests run only when you start them (System admin > Self-test).", tabs: ["basic"] },
  { id: "lite", guides: ["lite", "lab"], title: "EA Explorer Lite", tag: "One person", blurb: "EA Explorer on your own desktop for one person: this computer only, no sign-in, lighter (8 GB of memory), with an icon in the system tray to open it, start and stop it, and back it up to a folder of your choice. Windows.", tabs: ["lite"] },
  { id: "advanced", guides: ["deploy.md", "server", "remote", "new-machine", "external-db", "dns", "certificates", "security"], title: "Advanced install", blurb: "A server for a team, this machine or a remote one over SSH: the folders, HTTPS, the database, the add-ons, Jenkins, eax in its container.", tabs: ["new"] },
  { id: "guides", guides: ["deploy.md", "passwords.md", "backups-and-dr.md", "cloud.md", "jenkins.md", "testing.md"], title: "Setup guides", blurb: "Every job step by step, your values filled into each command: a laptop, a server, backups, restores, a DR site, switching to DR and back, upgrades, moving machines, security, a forgotten password or certificate, your own database, real certificates, Jenkins, database checks.", tabs: ["guides"] },
  { id: "backup", guides: ["backups", "restores", "backups-and-dr.md"], title: "Backup and restore", blurb: "Back up the whole installation, every model and project, or one; check it; copy it off the machine. Or restore from a backup.", tabs: ["backup", "restore"] },
  { id: "dr", guides: ["backups-and-dr.md", "catastrophe", "rebuild", "dr-site", "switch-to-dr", "dns", "pairings"], title: "Disaster recovery", blurb: "Test DR with the automated drill, make a DR pack to keep safe, or rebuild EA Explorer on a new machine from a pack.", tabs: ["drill", "drpack", "recover"] },
  { id: "upgrade", guides: ["upgrades", "release-packs", "move"], title: "Upgrade", blurb: "One release up, the safe way: a DR copy made and tested first, then the upgrade and its database scripts, then a test of the upgraded installation. One release at a time, from 14.8.0. No internet? A release pack, made where there is internet, installs or upgrades where there is none.", tabs: ["upgrade"] },
  { id: "cloud", guides: ["cloud.md"], title: "AWS and Azure", blurb: "EA Explorer in AWS (ECS on Fargate) or Azure (Container Apps) as native containers, no servers: the managed database and file storage, your domain with the cloud's certificate, backups, tests and upgrades from your command line.", tabs: ["cloud"] },
  // every eax command on one sheet, a PDF in the code repository (owner, 19 Dec 2026, 07:36 and 07:37: "In deploy it should be
  // one of the cards"; D1245): a card that opens it, no wizard
  { id: "cheatsheet", href: "https://github.com/gauravvermaea/EA-Explorer/blob/main/COMMON-COMMANDS.pdf", title: "Common commands (PDF)", blurb: "Every eax command on one sheet: what it does and two or three examples each, plus the recipes for a DR copy, DNS and certificates. Opens the PDF.", tabs: [] },
  { id: "commands", guides: ["passwords.md", "forgotten", "db-checks", "security"], title: "Commands", blurb: "The everyday admin commands: status, the passwords, someone locked out, maintenance, restarting, updating.", tabs: ["admin"] },
  { id: "jenkins", guides: ["jenkins.md", "jenkins"], title: "Jenkins", blurb: "Start Jenkins and open it in your browser: every eax command as a pipeline, with a history of each run.", tabs: ["jenkins"] },
  { id: "console", title: "Docker console", blurb: "Sign in to the machine and look at the containers: their state, one container's log, restart one, open a shell in one or in the database.", tabs: ["console", "shell"] },
  { id: "books", title: "Books and guides", blurb: "The books and guides as PDFs, on the website: deploying, backing up, recovering, and using EA Explorer.", tabs: ["books"] },
  { id: "test", guides: ["testing.md", "db-checks"], title: "Test an installation", blurb: "The smoke test, the full test, the backup and restore cases or every eax command, with eax or through Jenkins.", tabs: ["test"] },
];

const WHERE = ["where", "from_os", "server_os", "ssh_host", "ssh_user", "ssh_port", "ssh_key", "folder"];
const TABS = [
  { group: "Services", id: "managed", title: "Managed installation and services", quick: true, page: () => renderManaged(), steps: [], make: null },
  { group: "Install", id: "basic", title: "Basic install", quick: true, steps: [], make: null },
  { group: "Install", id: "lite", title: "EA Explorer Lite", quick: true, page: () => renderLite(), steps: [], make: null },
  { group: "Read", id: "books", title: "Books and guides", quick: true, page: () => renderBooks(), steps: [], make: null },
  { group: "Read", id: "guides", title: "Setup guides", quick: true, page: () => renderGuides(), steps: [], make: null },
  { group: "Install", id: "new", title: "New deployment", lead: "A new installation: the script checks the machine, installs what is missing, gets the deploy repository, makes the settings and the folders, pulls the images, starts EA Explorer and Jenkins, and gives you the passwords.",
    steps: [["Where", ["where", "from_os", "server_os", "ssh_host", "ssh_user", "ssh_port", "ssh_key", "folder", "version"]],
            ["New server", ["cloud_name", "region", "size", "ssh_pub", "cloud_db"], cloud],
            ["The installation", ["kind", "hostname", "http_port", "https_port", "install_docker"]],
            ["Mount points", ["mounts_note", "data_root", "db_dir", "docs_dir", "logs_dir", "backup_dir", "import_dir", "export_dir"]],
            ["Security", ["auth", "passwords", "save_logins", "logins_which", "logins_file"]],
            ["Database", ["db", "db_host", "db_port", "db_admin"]],
            ["What to switch on", ["jenkins", "reports", "documents", "library", "drawio"]]], make: makeNew },
  { group: "Install", id: "test", title: "Test it", lead: "Runs EA Explorer's tests on an installation, with eax or through Jenkins.",
    steps: [["Where", WHERE], ["How", ["runner", "jenkins_url", "jenkins_user", "test"]]], make: makeTest },
  { group: "Run it", id: "admin", title: "Admin commands", lead: "The everyday admin commands: status, the passwords, people locked out, backups, maintenance, updates.",
    steps: [["Where", WHERE], ["What", ["admin_task", "admin_user", "logins_which", "logins_file"]]], make: makeAdmin },
  { group: "Run it", id: "console", title: "Docker commands", lead: "Signs in to the machine and runs Docker's own commands for the situation: the containers, one container's log, restarting one, a shell in one, disk space.",
    steps: [["Where", WHERE], ["What", ["console_task", "service"]]], make: makeConsole },
  { group: "Run it", id: "shell", title: "A command shell", lead: "Opens a shell where eax is ready: on the machine in EA Explorer's folder, in eax's own container, in the api container or in the database.",
    steps: [["Where", WHERE], ["Which", ["shell_kind"]]], make: makeShell },
  { group: "Run it", id: "jenkins", title: "Jenkins", lead: "Starts Jenkins (every eax command as a pipeline, with a history) and opens it in your browser here, through an SSH tunnel for a server. Its admin login is shown.",
    steps: [["Where", WHERE], ["What", ["jenkins_task"]]], make: makeJenkins },
  { group: "Back up and recover", id: "backup", title: "Back up", lead: "An infrastructure backup, an application backup, or one model or project; checked, and copied off the machine if you want.",
    steps: [["Where", WHERE], ["What", ["runner", "jenkins_url", "jenkins_user", "backup_kind", "backup_tag", "model", "project", "copy_to"]]], make: makeBackup },
  { group: "Back up and recover", id: "restore", title: "Restore", lead: "Put an installation, the application, or one model or project back from a backup. A backup of the current state is taken first.",
    steps: [["Where", WHERE], ["What", ["runner", "jenkins_url", "jenkins_user", "installation", "restore_kind", "restore_name", "restore_what", "model", "project", "restore_file", "restore_mode", "new_name"]]], make: makeRestore },
  { group: "Back up and recover", id: "drill", title: "Test DR", lead: "The automated restore drill: a backup, the installation shut down, a copy rebuilt from it in another folder, restored, signed in to and compared. Your installation stays stopped while the DR copy runs (they share the ports).",
    steps: [["Where", WHERE], ["The drill", ["dr_folder", "temp_folder", "drill_smoke"]]], make: makeDrill },
  { group: "Upgrade", id: "upgrade", title: "Upgrade to the next release", lead: "One release at a time (from 14.8.0 on; three releases behind is three upgrades). First the DR check: a backup, a DR copy restored beside the installation and tested, the installation started again. Then the upgrade to the next published release: its own backup, the maintenance page, the release's images and its database scripts. Then a test of the upgraded installation. If the upgrade itself fails, the script stops and asks: roll back or leave it to look at. If the test after the upgrade fails, the upgrade stays and the findings are reported: it is never rolled back for that.",
    steps: [["Where", WHERE], ["The upgrade", ["up_from", "up_dr_test", "up_test"]]], make: makeUpgrade },
  { group: "Cloud", id: "cloud", title: "AWS and Azure", lead: "EA Explorer as native containers in AWS or Azure (Release 14.10): Terraform makes the network, the managed PostgreSQL, the file share, the secret store and the containers; the script runs the setup, starts them, prints the DNS records for your domain and tests it. Every password is made in the cloud and kept in its secret store: none is in the script.",
    steps: [["The cloud", ["cloud_kind", "from_os", "folder", "version"]], ["What", ["cloud_task", "cloud_domain", "cloud_region", "cloud_size", "cloud_jenkins", "cloud_test", "up_dr_test", "up_test"]]], make: makeCloud },
  { group: "Back up and recover", id: "drpack", title: "Do DR (make a DR pack)", lead: "A DR pack: a backup, the settings, EA Explorer's folder and the DR tool, with checksums and a fingerprint. Keep it off the machine: it holds every password and all the data.",
    steps: [["Where", WHERE], ["The pack", ["runner", "jenkins_url", "jenkins_user", "pack_folder", "copy_to"]]], make: makePack },
  { group: "Back up and recover", id: "recover", title: "Recover from DR", lead: "EA Explorer rebuilt on a new machine from a DR pack: the pack checked, the same release installed, everything restored and compared with the pack's fingerprint, then the smoke test.",
    steps: [["The new machine", ["where", "from_os", "server_os", "ssh_host", "ssh_user", "ssh_port", "ssh_key", "folder", "install_docker"]], ["The pack", ["pack_from"]]], make: makeRecover },
];

// ---------------------------------------------------------------- the page
let tile = null, tab = null, step = 0, guide = null;   // guide: the setup guide open (D1028)
const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const fn = (v) => (typeof v === "function" ? v() : v) || "";

function steps() { return tab.steps.filter((s) => !s[2] || s[2]()); }

function crumbs() {
  const t = TILES.find((x) => x.id === tile);
  const multi = t && t.tabs.length > 1 && tab;
  return `<p class="crumbs"><button id="home">← Everything</button>${multi ? ` · <button id="up">${esc(t.title)}</button>` : ""}</p>`;
}
function bindCrumbs() {
  if ($("#home")) $("#home").onclick = () => { tile = null; tab = null; step = 0; guide = null; render(); };
  if ($("#up")) $("#up").onclick = () => { tab = null; step = 0; render(); };
  document.querySelectorAll("[data-guide]").forEach((b) => b.onclick = () => {
    tile = "guides"; tab = TAB("guides"); step = 0; guide = b.dataset.guide; render();
  });
  document.querySelectorAll("[data-guide-list]").forEach((b) => b.onclick = () => {
    tile = "guides"; tab = TAB("guides"); step = 0; guide = null; render();
  });
}

// ---------------------------------------------------------------- the guides a kind of work has (D1028)
// a written guide of this repository (name.md, in guides/) or a setup guide (its id, opened on this page)
const DOCS = { "deploy.md": "Deploying, step by step", "passwords.md": "Passwords and sign-in", "backups-and-dr.md": "Backups and DR",
  "cloud.md": "AWS and Azure", "jenkins.md": "Jenkins", "testing.md": "Testing an installation" };
const SG = (id) => SETUP_GUIDES.find((g) => g.id === id);
function guideLink(x) {
  if (x.endsWith(".md")) return `<a href="${DEPLOY_REPO}/blob/main/guides/${x}">${esc(DOCS[x] || x)}</a>`;
  const g = SG(x);
  return g ? `<button class="linkish" data-guide="${esc(x)}">${esc(g.title)}</button>` : "";
}
function guidesLine(id) {
  const t = TILES.find((x) => x.id === id);
  const links = ((t && t.guides) || []).map(guideLink).filter(Boolean);
  return links.length ? `<p class="guides small">Guides: ${links.join(" · ")}</p>` : "";
}
const TAB = (id) => TABS.find((t) => t.id === id);

function render() {
  window.scrollTo(0, 0);
  if (!tile) {
    $("#main").innerHTML = `<h2>What do you want to do?</h2><p class="lead">Pick one: a few questions, then a script made for your case.</p>
      <div class="tiles">${TILES.filter((t) => !(IN_APP && t.web)).map((t, i) => t.href
        ? `<a class="tile" href="${esc(t.href)}" target="_blank" rel="noopener">${t.tag ? `<em class="tag">${esc(t.tag)}</em>` : ""}<b>${esc(t.title)} ↗</b><span>${esc(t.blurb)}</span></a>`
        : `<button class="tile${i === 0 ? " first" : ""}" data-tile="${t.id}">${t.tag ? `<em class="tag">${esc(t.tag)}</em>` : ""}<b>${esc(t.title)}</b><span>${esc(t.blurb)}</span></button>`).join("")}</div>`;
    $("#main").querySelectorAll("[data-tile]").forEach((b) => b.onclick = () => {
      tile = b.dataset.tile; const t = TILES.find((x) => x.id === tile);
      tab = t.tabs.length === 1 ? TAB(t.tabs[0]) : null; step = 0; render();
    });
    return;
  }
  if (!tab) {
    const t = TILES.find((x) => x.id === tile);
    $("#main").innerHTML = `${crumbs()}<h2>${esc(t.title)}</h2><p class="lead">${esc(t.blurb)}</p>${guidesLine(tile)}
      <div class="picks">${t.tabs.map((id) => `<button class="tile" data-tab="${id}"><b>${esc(TAB(id).title)}</b><span>${esc(TAB(id).lead)}</span></button>`).join("")}</div>`;
    bindCrumbs();
    $("#main").querySelectorAll("[data-tab]").forEach((b) => b.onclick = () => { tab = TAB(b.dataset.tab); step = 0; render(); });
    return;
  }
  if (tab.quick) { tab.page ? tab.page() : renderQuick(); return; }
  const st = steps(), last = step >= st.length;
  const bar = st.map((s, i) => `<span class="${i === step ? "on" : i < step ? "done" : ""}">${esc(s[0])}</span>`).join("") +
    `<span class="${last ? "on" : ""}">Your script</span>`;
  let body;
  if (last) {
    const s = build();
    const name = `ea-explorer-${tab.id}.${s.kind}`;
    const run = s.kind === "ps1" ? `powershell -ExecutionPolicy Bypass -File .\\${name}` : `bash ${name}`;
    body = `<h2>Your script</h2><p class="lead">Read it, then run it on this computer: <code>${esc(run)}</code></p>
      ${s.notes.map((n) => `<div class="note">${esc(n)}</div>`).join("")}
      <h3>What it will do</h3><ul class="check">${s.plan.map((p) => `<li>${esc(p)}</li>`).join("")}</ul>
      <div class="nav"><button class="primary" id="dl">Download ${esc(name)}</button><button class="secondary" id="copy">Copy</button>
      <button class="secondary" id="back">Back</button></div><pre id="script">${esc(s.text)}</pre>`;
    $("#main").innerHTML = `${crumbs()}<div class="card"><div class="steps">${bar}</div>${body}</div>`;
    $("#dl").onclick = () => download(name, s.text);
    $("#copy").onclick = () => navigator.clipboard && navigator.clipboard.writeText(s.text);
    $("#back").onclick = () => { step -= 1; render(); };
  } else {
    const [title, keys] = st[step];
    const fields = keys.filter((k) => !F[k].show || F[k].show()).map(fieldHtml).join("");
    body = `<h2>${esc(title)}</h2>${step === 0 ? `<p class="lead">${esc(tab.lead)}</p>${guidesLine(tile)}` : ""}${fields}
      <div class="nav">${step > 0 ? '<button class="secondary" id="back">Back</button>' : ""}
      <button class="primary" id="next">${step === st.length - 1 ? "Write my script" : "Next"}</button></div>`;
    $("#main").innerHTML = `${crumbs()}<div class="card"><div class="steps">${bar}</div>${body}</div>`;
    $("#main").querySelectorAll("[data-k]").forEach((el) => el.addEventListener("change", () => {
      A[el.dataset.k] = el.type === "radio" ? el.value : el.value.trim(); render();
    }));
    if ($("#back")) $("#back").onclick = () => { step -= 1; render(); };
    $("#next").onclick = () => {
      const bad = problems(keys.filter((k) => !F[k].show || F[k].show()));
      if (bad.length) {                         // a name in DNS, never an IP address (D1346): said, and not past this step
        $("#problems") && $("#problems").remove();
        $("#next").insertAdjacentHTML("beforebegin", `<div class="note" id="problems" role="alert">${bad.map(esc).join("<br>")}</div>`);
        return;
      }
      step += 1; render();
    };
  }
  bindCrumbs();
}

// ---------------------------------------------------------------- Books and guides: the printed guides on the website
// the website's front page opens that page of its newest release's copy (#to=, D838): the newest guides, always
const PRINTED_GUIDES = "https://gauravvermaea.github.io/EA-Explorer/index.html#to=printed-guides/index.html";
// ---------------------------------------------------------------- Managed installation and services (D1202)
// owner, 15 Dec 2026, 14:20: "Have a tab Manged installation or managed services as first one in deploy website": the
// first tile on the website's copy only (web: true; EA Explorer's own Setup page leaves it out), pointing at the owner
const MANAGED = "https://www.linkedin.com/in/gaurav-verma-2b8b141b/";
function renderManaged() {
  $("#main").innerHTML = `${crumbs()}<div class="card"><h2>Managed installation and services</h2>
    <p class="lead">Rather not run EA Explorer yourself? It can be installed, hosted and looked after for you.</p>
    <ul><li><b>Installed for you</b>: on your own servers, or in your own AWS or Azure account.</li>
    <li><b>Hosted for you</b>: EA Explorer as a service, with nothing to install.</li>
    <li><b>Looked after</b>: backups, disaster recovery, upgrades and monitoring.</li></ul>
    <div class="nav"><a class="primary button" href="${MANAGED}" target="_blank" rel="noopener">Contact for Managed Service and Hosting options</a></div>
    <p class="small">EA Explorer stays free and open source: the other tiles write the scripts to run it yourself.</p></div>`;
  bindCrumbs();
}

function renderBooks() {
  $("#main").innerHTML = `${crumbs()}<div class="card"><h2>Books and guides</h2>
    <p class="lead">EA Explorer's books and guides, as PDFs to download, read offline or print, are on its website.</p>
    <p class="guides small">The setup guides, step by step with your values: <button class="linkish" data-guide-list="1">Setup guides</button></p>
    <div class="nav"><a class="primary button" href="${PRINTED_GUIDES}">Open the printed guides</a></div>
    <p class="small">The newest release's guides; earlier releases' are listed on the website's front page.</p></div>`;
  bindCrumbs();
}

// ---------------------------------------------------------------- The setup guides (D1028)
// owner, 30 Nov 2026, 21:16: "can the tools -> Setup be in line with our deployment page and viceversa ... Overall both
// need to be identical and show full aspects. Both should link to guides where applicable". Each guide as a document:
// its values given once (kept in this browser, as on EA Explorer's Setup page), every command filled in for Windows or for
// Linux and macOS, to copy; nothing runs from here. The same rule for an optional value as eaxcli/setup.py's fill: left
// empty, its option goes with it.
const G_VALUES = "eax-setup-values", G_OS = "eax-setup-os", PLACE = /<([A-Z][A-Z_]*)>/g;
function stored(k, d) { try { const v = JSON.parse(localStorage.getItem(k) || "null"); return v == null ? d : v; } catch (e) { return d; } }
function store(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage blocked: typed again next time */ } }
function gfill(text, values, optional, command) {
  let t = text || "";
  if (command) {
    (optional || []).forEach((k) => {
      if (!String(values[k] || "").trim()) t = t.replace(new RegExp(`\\s+(--[a-z-]+\\s+|-[A-Z][A-Za-z]+\\s+)?<${k}>`, "g"), "");
    });
  }
  return t.replace(PLACE, (m, k) => (String(values[k] || "").trim() ? String(values[k]).trim() : m));
}
// escaped, with each value still to give marked
const marked = (t) => esc(t).replace(/&lt;([A-Z][A-Z_]*)&gt;/g, '<b class="missing">&lt;$1&gt;</b>');
const guideDoc = (g) => `${DEPLOY_REPO}/blob/main/guides/setup/${g.id}.md`;

function renderGuides() {
  const g = guide && SG(guide);
  if (!g) {
    const more = Object.keys(DOCS).map(guideLink).join(" · ");
    $("#main").innerHTML = `${crumbs()}<div class="card"><h2>Setup guides</h2>
      <p class="lead">Each guide as a document: give your values once (the server's name, where the files are) and every
      command in it is filled in, ready to copy. Nothing runs from here. The same guides are System admin &gt; Tools &gt; Setup
      in EA Explorer, <code>eax setup &lt;guide&gt;</code> on the machine, the <code>setup</code> pipeline in Jenkins, and the
      written guides.</p>
      <div class="tiles">${SETUP_GUIDES.map((x) => `<button class="tile" data-open="${esc(x.id)}"><b>${esc(x.title)}</b><span>${esc(x.for)}</span>
        <span class="small">${x.steps.length} steps${x.params.length ? `, ${x.params.length} value${x.params.length === 1 ? "" : "s"} to give` : ""}</span></button>`).join("")}</div>
      <p class="guides small">More guides: ${more}</p></div>`;
    $("#main").querySelectorAll("[data-open]").forEach((b) => b.onclick = () => { guide = b.dataset.open; render(); });
    bindCrumbs();
    return;
  }
  const values = stored(G_VALUES, {}), os = g.windows_only ? "windows" : stored(G_OS, /Windows/i.test(navigator.userAgent || "") ? "windows" : "unix");
  const optional = g.params.filter((p) => p.optional).map((p) => p.key);
  const commandOf = (st) => gfill(os === "windows" ? st.windows : st.unix, values, optional, true);
  const commands = g.steps.filter((st) => st.command).map(commandOf);
  const missing = g.params.filter((p) => !p.optional && !String(values[p.key] || "").trim());
  const used = TILES.filter((t) => (t.guides || []).includes(g.id) && t.id !== "guides");
  $("#main").innerHTML = `${crumbs()}<div class="card"><p class="crumbs"><button id="gback">← The setup guides</button></p>
    <h2>${esc(g.title)}</h2>
    <p class="lead">${esc(g.for)}. On the machine: <code>eax setup ${esc(g.id)}</code>; written: <a href="${guideDoc(g)}">the guide</a>.</p>
    ${used.length ? `<p class="guides small">For a script made for your case: ${used.map((t) => `<button class="linkish" data-tile-go="${esc(t.id)}">${esc(t.title)}</button>`).join(" · ")}</p>` : ""}
    ${g.params.length ? `<h3>Your values</h3><div class="values">${g.params.map((p) => `<div class="field"><label for="g_${esc(p.key)}">${esc(p.label)}${p.optional ? " (may be left out)" : ""}</label>
      <input type="text" id="g_${esc(p.key)}" data-gk="${esc(p.key)}" value="${esc(values[p.key] || "")}" placeholder="${esc(p.example)}"></div>`).join("")}</div>
      ${missing.length ? `<p class="small">Still to give: ${esc(missing.map((p) => p.label.toLowerCase()).join(", "))}. Until then the commands show where each goes.</p>` : ""}` : ""}
    ${g.windows_only ? `<p class="small">Windows only for now (PowerShell).</p>` : `<div class="field"><label>Commands for</label><div class="choices">
      <label><input type="radio" name="g_os" value="windows" ${os === "windows" ? "checked" : ""}>Windows (PowerShell)</label>
      <label><input type="radio" name="g_os" value="unix" ${os === "unix" ? "checked" : ""}>Linux or macOS</label></div></div>`}
    <div class="nav"><button class="secondary" id="g_all" ${commands.length ? "" : "disabled title=\"This guide has no commands\""}>Copy every command</button>
      <button class="secondary" id="g_dl">Download this guide</button><span class="small" id="g_said"></span></div>
    <ol class="guide-steps">${g.steps.map((st, i) => `<li><b>${esc(st.title)}</b><p>${marked(gfill(st.say, values))}</p>
      ${st.command ? `<pre>${marked(commandOf(st))}</pre><button class="secondary" data-copy="${i}">Copy</button>` : ""}</li>`).join("")}</ol></div>`;
  const said = (t) => { const el = $("#g_said"); if (el) { el.textContent = t; setTimeout(() => { el.textContent = ""; }, 2500); } };
  const copyText = (t) => (navigator.clipboard ? navigator.clipboard.writeText(t).then(() => said("Copied."),
    () => said("Your browser did not allow copying: select the command and copy it.")) : said("Select the command and copy it."));
  $("#gback").onclick = () => { guide = null; render(); };
  $("#main").querySelectorAll("[data-gk]").forEach((el) => el.addEventListener("change", () => {
    store(G_VALUES, { ...stored(G_VALUES, {}), [el.dataset.gk]: el.value }); render();
  }));
  $("#main").querySelectorAll("input[name=g_os]").forEach((el) => el.addEventListener("change", () => { store(G_OS, el.value); render(); }));
  $("#main").querySelectorAll("[data-copy]").forEach((b) => b.onclick = () => copyText(commandOf(g.steps[Number(b.dataset.copy)])));
  $("#main").querySelectorAll("[data-tile-go]").forEach((b) => b.onclick = () => {
    tile = b.dataset.tileGo; const t = TILES.find((x) => x.id === tile); tab = t.tabs.length === 1 ? TAB(t.tabs[0]) : null; step = 0; guide = null; render();
  });
  if (commands.length) $("#g_all").onclick = () => copyText(commands.join("\n"));
  $("#g_dl").onclick = () => {
    const lines = [`# ${g.title}`, "", `${g.for}.`, ""];
    if (g.params.length) {
      lines.push("## Your values", "");
      g.params.forEach((p) => lines.push(`- ${p.label}: ${String(values[p.key] || "").trim() || `<${p.key}> (not given)`}`));
      lines.push("");
    }
    lines.push(`## Steps (${os === "windows" ? "Windows, PowerShell" : "Linux or macOS"})`, "");
    g.steps.forEach((st, i) => { lines.push(`### ${i + 1}. ${st.title}`, "", gfill(st.say, values), ""); if (st.command) lines.push("```", commandOf(st), "```", ""); });
    download(`${g.id}.md`, lines.join("\n"));
  };
  bindCrumbs();
}

// ---------------------------------------------------------------- The basic install: no questions, one file to run
function renderQuick() {
  $("#main").innerHTML = `${crumbs()}<div class="card"><h2>Basic install: EA Explorer on this computer, no questions</h2>
    <p class="lead">No questions. Download the file for your computer and run it: it installs what is missing (Docker, and
    on Windows Docker Desktop), gets EA Explorer, starts it, shows you the passwords and opens it in your browser. No test runs by itself: start the smoke test (minutes) or the full test (hours) on System admin > Self-test when you want. It is the
    laptop setup: for trying it, one person or a demo, never for a team (the server tabs are for that).</p>${guidesLine("basic")}
    ${fieldHtml("version")}
    <div class="nav"><button class="primary" id="dl_win">Download for Windows (${esc(pickedVersion())})</button>
      <button class="primary" id="dl_sh">Download for Linux or macOS (${esc(pickedVersion())})</button></div>
    <p class="small" id="dl_said"></p>
    <p class="small">Or in a Linux or macOS terminal, in one go:<br><code>curl -fsSL ${esc(basicUrl(pickedVersion(), "sh"))} -o ea-explorer-basic.sh && bash ea-explorer-basic.sh</code></p>
    <h3>Windows</h3>
    <ul class="check"><li>Double-click <code>ea-explorer-basic.cmd</code>. A window shows each step. If Windows says it protected your PC,
      press <b>More info</b>, then <b>Run anyway</b> (the file is not signed).</li>
      <li>Docker Desktop is installed if it is missing (Windows asks for an administrator's yes, and may ask to restart: run the file again after).</li>
      <li>EA Explorer goes in <code>%USERPROFILE%\\EA-Explorer</code>. The first start takes 10 to 20 minutes (the images are downloaded once).</li></ul>
    <h3>Linux or macOS</h3>
    <ul class="check"><li>In a terminal: <code>bash ea-explorer-basic.sh</code>. It asks for your password (sudo) only to install Docker.</li>
      <li>macOS needs Docker Desktop: the script installs it with Homebrew when Homebrew is there, or says where to get it.</li>
      <li>EA Explorer goes in <code>~/ea-explorer</code>.</li></ul>
    <p class="small">Needs 16 GB of memory and 30 GB of free disk. Afterwards, in its folder: <code>eax stop</code>, <code>eax up</code>,
      <code>eax logins</code>. Ready for more? The other tabs write scripts for servers, tests, backups and DR.</p></div>`;
  $("#dl_win").onclick = () => basicDownload("cmd");
  $("#dl_sh").onclick = () => basicDownload("sh");
  $("#main").querySelectorAll("[data-k]").forEach((el) => el.addEventListener("change", () => { A[el.dataset.k] = el.value; render(); }));
  bindCrumbs();
}

// EA Explorer Lite (Release 16, R27.11; D1078, D1083): one person on their own desktop, Windows, one file to run.
// Lite came in 16.0.0: only releases from then on are offered, and this page's own release when it is newer than every
// published one (a release candidate being tried, D1088), whose install comes from this page and the deploy repository's main.
const LITE_FROM = "16.0.0";
const isCandidate = (v) => v === VERSION && !RELEASES.includes(v) && vcmp(v, RELEASES[0] || "0.0.0") > 0;
function liteVersions() {
  const out = RELEASES.filter((v) => vcmp(v, LITE_FROM) >= 0);
  if (!out.includes(VERSION) && vcmp(VERSION, out[0] || "0.0.0") > 0 && vcmp(VERSION, LITE_FROM) >= 0) out.unshift(VERSION);
  return out;
}
const liteVersion = () => (liteVersions().includes(A.lite_version) ? A.lite_version : liteVersions()[0]);
function liteVersionHtml() {
  const vs = liteVersions();
  return `<div class="field"><label>Which release</label><div class="choices">${vs.map((v, i) =>
    `<label><input type="radio" name="lite_version" value="${esc(v)}" data-lv="1" ${v === liteVersion() ? "checked" : ""}>${esc(v)}${
      isCandidate(v) ? " (release candidate, to try)" : i === 0 ? " (the newest)" : ""}</label>`).join("")}</div>
    <div class="hint">Lite came in ${LITE_FROM}: only releases from then on have it.</div></div>`;
}
function renderLite() {
  $("#main").innerHTML = `${crumbs()}<div class="card"><h2>EA Explorer Lite: one person, on your own desktop</h2>
    <p class="lead">For an independent consultant or a lone architect: EA Explorer on this computer only, with no sign-in,
    lighter than the full EA Explorer (8 GB of memory is enough), and an icon in the system tray to open it, start and stop
    it, and back it up to a folder you choose (a OneDrive, Google Drive or Dropbox folder takes the backups off this
    computer). Models, projects, views, the library, reports and your own AI all work as in the full EA Explorer; what Lite
    does not offer (people and access, other sites, disaster recovery, the self-test) is shown greyed out.</p>${guidesLine("lite")}
    ${liteVersionHtml()}
    <div class="nav"><button class="primary" id="dl_lite">Download for Windows (${esc(liteVersion())})</button></div>
    <p class="small" id="dl_said"></p>
    <ul class="check"><li>Double-click <code>ea-explorer-lite.cmd</code>. A window shows each step. If Windows says it protected your PC,
      press <b>More info</b>, then <b>Run anyway</b> (the file is not signed).</li>
      <li>Docker Desktop: found and started, or installed from Docker's own installer if it is missing (Windows asks for an
      administrator's yes, and may ask to restart: run the file again after). Docker Desktop is free for individuals and small
      organisations; larger ones need Docker's own subscription.</li>
      <li>EA Explorer Lite goes in <code>%USERPROFILE%\\EA-Explorer-Lite</code>; its tray app is in the Start menu and starts when you sign in.</li>
      <li>EA Explorer Lite and the full EA Explorer are not run on one computer at the same time.</li></ul>
    <p class="small">Needs Windows 10 or 11, 8 GB of memory and 20 GB of free disk. A model or project moves to a full
    EA Explorer as a package whenever you need a team.</p></div>`;
  $("#dl_lite").onclick = () => basicDownload("cmd", "lite", liteVersion());
  $("#main").querySelectorAll("[data-lv]").forEach((el) => el.addEventListener("change", () => { A.lite_version = el.value; render(); }));
  bindCrumbs();
}

// the basic install of a release (D986): its own file from the deploy repository at its tag, so an older release gets
// its own script; this page's copy when GitHub cannot be reached and it is this page's release
const RAW = DEPLOY_REPO.replace("https://github.com/", "https://raw.githubusercontent.com/");
const basicUrl = (v, kind, which = "basic") => `${RAW}/v${v}/downloads/ea-explorer-${which}.${kind}`;
async function basicDownload(kind, which = "basic", version = "") {
  const v = version || pickedVersion(), name = `ea-explorer-${which}.${kind}`, said = $("#dl_said");
  const candidate = isCandidate(v);       // not published yet: this page's copy, which takes the deploy repository's main (D1088)
  let text = "";
  if (!IN_APP && !candidate) { try { const res = await fetch(basicUrl(v, kind, which), { cache: "no-cache" }); if (res.ok) text = await res.text(); } catch (e) { text = ""; } }
  if (!text && v === VERSION) { try { const res = await fetch(`downloads/${name}`, { cache: "no-cache" }); if (res.ok) text = await res.text(); } catch (e) { text = ""; } }
  if (!text) { if (said) said.textContent = `The ${v} ${which === "lite" ? "Lite" : "basic"} install could not be fetched from the deploy repository just now: try again, or pick ${VERSION}.`; return; }
  // a release's script takes that release's files (older scripts took the newest); a release candidate keeps main
  if (!candidate) text = text.replace(/archive\/refs\/heads\/main\.(tar\.gz|zip)/g, (m, ext) => `archive/refs/tags/v${v}.${ext}`);
  download(name, text);
  if (said) said.textContent = `Downloaded ${name} for EA Explorer ${v}.`;
}

// hints and notes are this page's own text (they may hold <code>); what people type is always escaped
// EA Explorer always goes by DNS (owner, 29 Dec 2026, 08:30: "In the deploy site it asks for ip address in advance install
// this wont work, we always need DNS so fix the scripts"; D1346): reports.<name> and docs.<name> need a name, and so does
// the certificate. isIp(): an IPv4 or IPv6 address; dnsName(): a host name of two or more parts, letters, digits and hyphens
function isIp(v) {
  const t = String(v || "").trim().replace(/^\[|\]$/g, "");
  return /^\d{1,3}(\.\d{1,3}){3}$/.test(t) || (t.includes(":") && /^[0-9a-f:.%]+$/i.test(t));
}
function dnsName(v) {
  const t = String(v || "").trim().toLowerCase().replace(/\.$/, "");
  return !isIp(t) && /^(?=.{1,253}$)[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+$/.test(t);
}
function problems(keys) {
  const out = [];
  if (keys.includes("ssh_host") && A.where === "ssh") {
    if (!A.ssh_host) out.push("Give the server's DNS name.");
    else if (isIp(A.ssh_host)) out.push(`${A.ssh_host} is an IP address: give the server's DNS name (e.g. ea-server.example.org). EA Explorer always goes by DNS.`);
    else if (!dnsName(A.ssh_host)) out.push(`${A.ssh_host} is not a DNS name: letters, digits and hyphens, in parts separated by dots.`);
  }
  if (keys.includes("hostname") && A.kind === "server") {
    if (!A.hostname) out.push("Give the name people will open, e.g. ea.example.org (with reports.<name> and docs.<name> in DNS too).");
    else if (isIp(A.hostname)) out.push(`${A.hostname} is an IP address: Reports and Documents are at reports.<name> and docs.<name>, and the certificate covers all three, so EA Explorer needs a DNS name.`);
    else if (!dnsName(A.hostname)) out.push(`${A.hostname} is not a DNS name (no https://, port or path): e.g. ea.example.org.`);
  }
  return out;
}

function fieldHtml(k) {
  const f = F[k];
  if (f.type === "note") return `<div class="info">${fn(f.text)}</div>`;
  const h = fn(f.hint);
  const hint = h ? `<div class="hint">${h}</div>` : "";
  if (f.type === "choice") {
    return `<div class="field"><label>${esc(f.label)}</label><div class="choices">${f.choices.map(([v, l]) =>
      `<label><input type="radio" name="${k}" value="${esc(v)}" data-k="${k}" ${A[k] === v ? "checked" : ""}>${esc(l)}</label>`).join("")}</div>${hint}</div>`;
  }
  return `<div class="field"><label for="f_${k}">${esc(f.label)}</label><input type="text" id="f_${k}" data-k="${k}" value="${esc(A[k])}" placeholder="${esc(fn(f.placeholder))}">${hint}</div>`;
}

function download(name, text) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type: "text/plain" }));
  a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// ---------------------------------------------------------------- writing the scripts
// A bash script runs here and sends each command to the server over SSH (Linux, macOS), or runs on this machine.
// From Windows to a server, a PowerShell script copies the same bash script to the server and runs it there, so a
// Windows computer needs only its own ssh. Windows as the machine itself: PowerShell with eax.cmd.
let MODE = "client";                       // "server": the bash is written to run on the server itself
const overSsh = () => remote() && MODE === "client";
const q = (s) => "'" + String(s).replace(/'/g, "'\\''") + "'";
const pq = (s) => "'" + String(s).replace(/'/g, "''") + "'";
const val = (k) => A[k] || fn(F[k] && F[k].placeholder);
const useContainer = () => !serverWin();                    // eax runs in its container wherever it can (D981)
const ANSI = "sed -E 's/\\x1b\\[[0-9;]*[A-Za-z]//g'";

function build() {
  MODE = "client";
  const r = tab.make();
  if (r.whole) return { kind: isWin() ? "ps1" : "sh", plan: r.plan, notes: r.notes,
    text: isWin() ? `${header(r.title, r.plan)}\n${r.ps}\n` : `#!/usr/bin/env bash\n${header(r.title, r.plan)}\n${r.sh}\n` };
  if (serverWin()) return { kind: "ps1", plan: r.plan, notes: r.notes, text: `${header(r.title, r.plan)}\n${psCommon()}\n${r.ps}\n` };
  if (remote() && isWin()) {
    if (cloud()) r.notes.unshift("Making a cloud server needs the cloud's own tool in bash: run this script in WSL (Windows Subsystem for Linux).");
    else {
      MODE = "server";
      const s = tab.make();
      MODE = "client";
      return { kind: "ps1", plan: r.plan, notes: r.notes, text: psRemote(r.title, r.plan, s.sh, s.before || [], s.after || []) };
    }
  }
  return { kind: "sh", plan: r.plan, notes: r.notes, text: `#!/usr/bin/env bash\n${header(r.title, r.plan)}\n${shCommon()}\n${r.sh}\n` };
}

function header(title, plan) {
  const when = new Date().toISOString().slice(0, 16).replace("T", " ");
  const lines = [`EA Explorer ${tab && ["new", "basic"].includes(tab.id) ? pickedVersion() : latest()}: ${title}`, `Written by the deploy page on ${when} UTC. It holds no password.`, "", "What it does:", ...plan.map((p) => "  - " + p)];
  return lines.map((l) => (l ? "# " + l : "#")).join("\n");
}

// The common part of every bash script: on the machine itself, or over SSH
function shCommon() {
  return `set -euo pipefail
FOLDER=${q(folder())}
${overSsh() ? `HOST=${q(A.ssh_host || "")}
SSH_USER=${q(A.ssh_user)}
SSH_PORT=${q(A.ssh_port || "22")}
SSH_KEY=${q(A.ssh_key)}
SSH_KEY="\${SSH_KEY/#\\~/$HOME}"
ssh_opts=(-i "$SSH_KEY" -p "$SSH_PORT" -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30)
scp_opts=(-i "$SSH_KEY" -P "$SSH_PORT" -o StrictHostKeyChecking=accept-new)
# on(): a command on the server, its output here; there(): a bash script (standard input) on the server
on() { ssh "\${ssh_opts[@]}" -t "$SSH_USER@$HOST" "$@"; }
on_quiet() { ssh "\${ssh_opts[@]}" "$SSH_USER@$HOST" "$@"; }
there() { ssh "\${ssh_opts[@]}" "$SSH_USER@$HOST" "env $(printf '%q ' "$@") bash -s"; }` : `FOLDER="\${FOLDER/#\\~/$HOME}"
on() { bash -c "$*"; }
on_quiet() { bash -c "$*"; }
there() { env "$@" bash -s; }`}
step() { printf '\\n\\033[36m== %s\\033[0m\\n' "$*"; }
stop() { printf '\\033[31mSTOPPED: %s\\033[0m\\n' "$*"; exit 1; }
EAX=${useContainer() ? "'bash ./eax'" : "'bash ./eax.sh'"}
# eax(): one eax command in EA Explorer's folder on the machine
eax() { on "cd $FOLDER && $EAX $*"; }
`;
}
function shCommonServer() { const m = MODE; MODE = "server"; const s = shCommon(); MODE = m; return s; }

const PS_SAVE = `function Save-Private([string]$File, [string[]]$Lines) {
  $esc = [char]27; $Lines = $Lines | ForEach-Object { $_ -replace "$esc\\[[0-9;]*[A-Za-z]", "" }
  [IO.File]::WriteAllLines($File, $Lines)
  icacls $File /inheritance:r /grant:r "$($env:USERNAME):F" | Out-Null
  Write-Host "Saved to $File (only you can read it). Put the passwords in your password manager, then delete the file." -ForegroundColor Yellow
}`;

function psCommon() {
  return `$ErrorActionPreference = "Stop"
$Folder = ${pq(folder())}
function Eax([string]$Words) { Push-Location $Folder; try { & .\\eax.cmd @($Words -split ' '); if ($LASTEXITCODE -ne 0) { throw "eax $Words failed" } } finally { Pop-Location } }
function Step([string]$Text) { Write-Host ""; Write-Host "== $Text" -ForegroundColor Cyan }
${PS_SAVE}
`;
}

// Windows to a server: the bash script copied there and run there; before/after: PowerShell on this computer
function psRemote(title, plan, sh, before, after) {
  return `${header(title + " (from Windows: run on the server over SSH)", plan)}
$ErrorActionPreference = "Stop"
$HostName = ${pq(A.ssh_host || "")}
$SshUser = ${pq(A.ssh_user)}
$SshPort = ${pq(A.ssh_port || "22")}
$SshKey = ${pq(A.ssh_key)}
$Folder = ${pq(folder())}
$Ssh = @("-i", $SshKey, "-p", $SshPort, "-o", "StrictHostKeyChecking=accept-new", "-o", "ServerAliveInterval=30")
$Scp = @("-i", $SshKey, "-P", $SshPort, "-o", "StrictHostKeyChecking=accept-new")
if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) { throw "Windows' OpenSSH client is missing: Settings > System > Optional features > OpenSSH Client." }
${PS_SAVE}
${before.join("\n")}
# The part that runs on the server (bash), copied there and run there
$Script = @'
${shCommonServer()}
${sh}
'@
$tmp = Join-Path $env:TEMP "ea-explorer-$PID.sh"
[IO.File]::WriteAllText($tmp, ($Script -replace "\`r\`n", "\`n"))
& scp @Scp $tmp "$($SshUser)@$($HostName):/tmp/ea-explorer-run.sh"; if ($LASTEXITCODE -ne 0) { throw "Could not copy the script to the server." }
Remove-Item $tmp
& ssh @Ssh -t "$SshUser@$HostName" "bash /tmp/ea-explorer-run.sh; s=\`$?; rm -f /tmp/ea-explorer-run.sh; exit \`$s"
if ($LASTEXITCODE -ne 0) { throw "Stopped on the server (its words are above)." }
${after.join("\n")}
`;
}

// Jenkins: a pipeline started over its API, on the machine (the token asked for here, passed on standard input)
function shJenkins(job, params) {
  const p = Object.entries(params).map(([k, v]) => `--data-urlencode ${q(k + "=" + v)}`).join(" ");
  return `read -r -s -p "Your Jenkins API token (Jenkins > your name > Security > API token): " TOKEN; echo
printf '%s\\n' "$TOKEN" | on_quiet "read -r T; curl -fsS -X POST -u ${A.jenkins_user}:\\"\\$T\\" ${A.jenkins_url}/job/eax/job/${job}/buildWithParameters ${p.replace(/"/g, '\\"')} && echo 'Started: ${A.jenkins_url}/job/eax/job/${job}/'"
unset TOKEN
echo "Follow it in Jenkins (the Jenkins tab of the deploy page opens it)."`;
}
const eaxOrJenkins = (cmd, job, params) => A.runner === "jenkins" ? shJenkins(job, params) : `eax ${cmd}`;

// the passwords downloaded to a file on this computer (bash: here; PowerShell: after the server part)
const loginWords = (which) => which === "all" ? "logins --yes" : "logins --admins --yes";
function shSaveLogins(file, which) {
  return `LOGINS_FILE=${q(file)}; LOGINS_FILE="\${LOGINS_FILE/#\\~/$HOME}"
( umask 077; on_quiet "cd $FOLDER && $EAX ${loginWords(which)}" | ${ANSI} > "$LOGINS_FILE" )
chmod 600 "$LOGINS_FILE"
echo "Saved to $LOGINS_FILE (only you can read it). Put the passwords in your password manager, then delete the file."`;
}
function psSaveLogins(file, which, local) {
  return local
    ? `Push-Location $Folder; try { $out = & .\\eax.cmd ${loginWords(which)} } finally { Pop-Location }\nSave-Private ${pq(file)} $out`
    : `$out = & ssh @Ssh "$SshUser@$HostName" "cd $Folder && ${useContainer() ? "bash ./eax" : "bash ./eax.sh"} ${loginWords(which)}"\nSave-Private ${pq(file)} $out`;
}
const loginsFile = () => A.logins_file || fn(F.logins_file.placeholder);
const savesHere = () => MODE === "client" || !remote();     // the bash itself can write the file on this computer

// ---------------------------------------------------------------- 1. a new deployment
function folderSettings() {
  const out = [["EAX_DATA_ROOT", A.data_root || (A.kind === "server" && !serverWin() ? "/srv/eax" : "")], ["EAX_DATA_DIR", A.db_dir],
    ["EAX_DOCS_DIR", A.docs_dir], ["EAX_LOGS_DIR", A.logs_dir], ["EAX_BACKUP_DIR", A.backup_dir], ["EAX_IMPORT_DIR", A.import_dir],
    ["EAX_EXPORT_DIR", A.export_dir]];
  return out.filter(([, v]) => v).map(([k, v]) => [k, v.replace(/\\/g, "/")]);
}

function makeNew() {
  const plan = [], notes = [];
  if (cloud()) plan.push(`Create a server in ${({ aws: "AWS", azure: "Azure", do: "DigitalOcean" })[A.where]} (${val("region")}, ${val("size")}), with Docker, ports 22, 80 and 443 open${A.cloud_db === "yes" ? ", and a managed PostgreSQL" : ""}`);
  plan.push(remote() ? `Connect to ${cloud() ? "the new server" : A.ssh_host} over SSH as ${A.ssh_user}` : "Work on this machine");
  plan.push("Check Docker and Compose" + (A.install_docker === "yes" && !serverWin() ? ", installing Docker when it is missing" : ""), "Check disk and memory");
  plan.push(`Get the deploy repository at release ${pickedVersion()} (v${pickedVersion()}) into ${folder()}`, `Make the settings (${A.kind}${A.kind === "server" ? ", strong random passwords" : ""}) and your choices`);
  const fs = folderSettings();
  if (fs.length) plan.push("Make the folders: " + fs.map(([k, v]) => `${({ EAX_DATA_ROOT: "base", EAX_DATA_DIR: "databases", EAX_DOCS_DIR: "documents", EAX_LOGS_DIR: "logs", EAX_BACKUP_DIR: "backups", EAX_IMPORT_DIR: "imports", EAX_EXPORT_DIR: "exports" })[k]} ${v}`).join(", ") + (serverWin() ? "" : "; stop if the databases' folder is on a network share"));
  if (A.db !== "containers") plan.push("Point EA Explorer at your PostgreSQL (after your DBA has run deploy/external-db/prepare.sql)");
  plan.push(`Pull the images (${REGISTRY}<image>:${pickedVersion()})`, "Start EA Explorer and wait until it answers");
  if (A.jenkins === "yes") plan.push("Start Jenkins and its agent");
  plan.push(A.save_logins === "file" ? `Show the admin passwords, and save the ${A.logins_which === "all" ? "" : "admin "}passwords to ${loginsFile()} on this computer` : "Show the admin passwords on the screen");
  if (A.kind === "laptop") notes.push("A laptop installation uses simple shared passwords: for one person or a demo, never for a team.");
  if (A.db !== "containers") notes.push("Before running it: your DBA prepares the database server once with deploy/external-db/prepare.sql (eax setup external-db --dba prints the command).");
  if (cloud()) notes.push("You need the cloud's command-line tool signed in on this computer (aws configure / az login / doctl auth init). The script creates billable resources: check the size and region.");
  if (A.save_logins === "file") notes.push("The passwords file is readable by you only. Move the passwords into your password manager and delete the file.");
  const services = ["reports", "documents", "library", "drawio"].filter((s) => A[s] === "off");
  const after = A.save_logins === "file" ? [psSaveLogins(loginsFile(), A.logins_which, false)] : [];
  const sh = `${cloud() && MODE === "client" ? cloudPart() : ""}
${A.kind === "server" && A.hostname ? `step "0. DNS: ${A.hostname}, reports.${A.hostname} and docs.${A.hostname}"
there NAME=${q(A.hostname)} <<'EOS'
# EA Explorer always goes by DNS (D1346): the three names must resolve on the machine before anything is installed
found() { getent hosts "$1" >/dev/null 2>&1 || nslookup "$1" >/dev/null 2>&1 || host "$1" >/dev/null 2>&1 || dscacheutil -q host -a name "$1" 2>/dev/null | grep -q ip_address; }
missing=""
for n in "$NAME" "reports.$NAME" "docs.$NAME"; do if found "$n"; then echo "   in DNS: $n"; else missing="$missing $n"; fi; done
[ -z "$missing" ] || { echo "STOPPED: not in DNS:$missing. Make DNS records pointing at this server for all three, then run this again."; exit 1; }
EOS
` : ""}step "1. The machine"
there INSTALL=${q(A.install_docker)} <<'EOS'
set -e
if ! command -v docker >/dev/null; then
  [ "$INSTALL" = yes ] || { echo "STOPPED: Docker is not installed (https://docs.docker.com/engine/install/)."; exit 1; }
  echo "Docker is missing: installing it with Docker's own installer..."
  curl -fsSL https://get.docker.com | sudo sh
  sudo usermod -aG docker "$USER"
  echo "Docker is installed. Sign in again (so the docker group applies) and run this script again."; exit 1
fi
docker info >/dev/null 2>&1 || sudo systemctl start docker || { echo "STOPPED: Docker does not answer: start it, and check you are in the docker group."; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "STOPPED: Docker Compose (docker-compose-plugin) is missing."; exit 1; }
command -v git >/dev/null || { (command -v apt-get >/dev/null && sudo apt-get install -y git) || (command -v dnf >/dev/null && sudo dnf install -y git) || (command -v yum >/dev/null && sudo yum install -y git); }
g=$(df -Pk / | awk 'NR==2 {print int($4/1048576)}'); echo "   free disk: $g GB"; [ "$g" -ge 20 ] || echo "   warn: 20 GB or more is advised"
m=$(awk '/MemTotal/ {print int($2/1048576)}' /proc/meminfo 2>/dev/null || echo 16); echo "   memory: $m GB"; [ "$m" -ge 15 ] || echo "   warn: 16 GB of memory or more is advised"
EOS

step "2. The deploy repository (v${pickedVersion()})"
on "if [ -d $FOLDER/.git ]; then cd $FOLDER && git fetch --tags --quiet && git checkout --quiet ${q("v" + pickedVersion())}; else ${remote() ? "sudo mkdir -p $FOLDER && sudo chown \\$USER $FOLDER && " : ""}git clone --quiet --branch ${q("v" + pickedVersion())} ${DEPLOY_REPO}.git $FOLDER; fi"

step "3. The settings"
on "cd $FOLDER && if [ -f work/eaexplorer.env ]; then echo '   kept: work/eaexplorer.env is already there'; else EAX_NONINTERACTIVE=1 $EAX init ${A.kind} --${A.auth}${A.kind === "server" && A.hostname ? " --hostname " + A.hostname : ""}; fi"
# setting(): one setting written into work/eaexplorer.env
setting() { on "cd $FOLDER && if grep -q '^$1=' work/eaexplorer.env; then sed -i.bak 's|^$1=.*|$1=$2|' work/eaexplorer.env; else echo '$1=$2' >> work/eaexplorer.env; fi"; }
${[["EAX_HOSTNAME", A.kind === "server" ? A.hostname : ""], ["EAX_HTTP_PORT", A.http_port], ["EAX_HTTPS_PORT", A.https_port]].filter(([, v]) => v).map(([k, v]) => `setting ${k} ${q(v)}`).join("\n")}
${fs.length ? `
step "4. The folders (mount points)"
${fs.map(([k, v]) => `setting ${k} ${q(v)}`).join("\n")}
there DB=${q(A.db_dir || sub("databases"))} BASE=${q(base())} <<'EOS'
set -e
# fstype(): the file system a folder is on (the folder made first); network(): whether that is a share
fstype() { mkdir -p "$1" 2>/dev/null || sudo mkdir -p "$1"; sudo chown "$USER" "$1" 2>/dev/null || true; df -PT "$1" | awk 'NR==2 {print $2}'; }
network() { case "$1" in nfs*|cifs|smb*|fuse.sshfs|9p|glusterfs|ceph|lustre|davfs) return 0 ;; *) return 1 ;; esac; }
if [ -n "$BASE" ]; then t=$(fstype "$BASE"); if network "$t"; then echo "   warn: the base folder $BASE is on a network share ($t); a local disk is advised."; else echo "   base folder: $BASE ($t, local)"; fi; fi
if [ -n "$DB" ]; then t=$(fstype "$DB"); if network "$t"; then echo "STOPPED: the databases' folder $DB is on a network share ($t). PostgreSQL needs the machine's own disk: give a local folder."; exit 1; fi; echo "   databases: $DB ($t, local)"; fi
EOS
on "cd $FOLDER && $EAX folders"` : ""}
${A.db !== "containers" ? `eax setup external-db --host ${q(A.db_host || "$DB_HOST")} --port ${q(A.db_port)} --admin-user ${q(A.db_admin)}` : ""}
${services.map((s) => `eax service ${s} off`).join("\n")}
${A.passwords === "set" ? `echo "Type the Super Admin's password (it goes into the settings on the machine, nowhere else):"
eax secrets set EAX_FIRST_ADMIN_PASSWORD` : ""}

step "5. The images (${pickedVersion()})"
eax images pull

step "6. Starting EA Explorer (the first start takes several minutes)"
eax up --wait-all
${A.jenkins === "yes" ? `\nstep "7. Jenkins"\neax jenkins up\n` : ""}
step "Done: the admin logins (save them in your password manager)"
eax url || true
eax logins --admins --yes
${A.save_logins === "file" && savesHere() ? shSaveLogins(loginsFile(), A.logins_which) : ""}
cat <<'TEXT'

eax runs in its own container. To give it commands, log into it on the machine:
  cd ${folder()} && ./eax shell        (the prompt says eax: ; exit leaves)
Then: eax logins --admins  (the admin and break-glass accounts)   eax logins  (every login)
      eax test smoke  (minutes)   eax test full  (hours)   Jenkins: the deploy page's Jenkins tab opens it
The deploy page's other tabs write the scripts to run, test, back up, test DR, make a DR pack, recover and restore.
TEXT`;
  return { title: "a new deployment", plan, notes, sh, ps: psNewLocal(fs, services), after };
}

function psNewLocal(fs, services) {
  const dns = A.kind === "server" && A.hostname ? `Step "0. DNS: ${A.hostname}, reports.${A.hostname} and docs.${A.hostname}"
# EA Explorer always goes by DNS (D1346): the three names must resolve before anything is installed
$Missing = @(${pq(A.hostname)}, ${pq("reports." + A.hostname)}, ${pq("docs." + A.hostname)} | Where-Object { -not (Resolve-DnsName $_ -ErrorAction SilentlyContinue) })
if ($Missing.Count) { throw "Not in DNS: $($Missing -join ', '). Make DNS records pointing at this machine for all three, then run this again." }
Write-Host "   in DNS: ${A.hostname}, reports.${A.hostname}, docs.${A.hostname}"

` : "";
  return `${dns}Step "1. This machine"
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { throw "Docker Desktop is not installed: https://docs.docker.com/desktop/setup/install/windows-install/" }
docker info *> $null; if ($LASTEXITCODE -ne 0) { throw "Docker Desktop is not running: start it, wait until it says running, and run this again." }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "git is not installed: https://git-scm.com/download/win" }

Step "2. The deploy repository (v${pickedVersion()})"
if (Test-Path (Join-Path $Folder ".git")) { git -C $Folder fetch --tags --quiet; git -C $Folder checkout --quiet ${pq("v" + pickedVersion())} }
else { git clone --quiet --branch ${pq("v" + pickedVersion())} ${DEPLOY_REPO}.git $Folder }

Step "3. The settings"
if (-not (Test-Path (Join-Path $Folder "work\\eaexplorer.env"))) { $env:EAX_NONINTERACTIVE = "1"; Eax "init ${A.kind} --${A.auth}${A.kind === "server" && A.hostname ? " --hostname " + A.hostname : ""}" }
# Set-Setting: one setting in work\\eaexplorer.env (paths kept with /, which Docker reads on Windows too)
function Set-Setting([string]$Key, [string]$Value) {
  $f = Join-Path $Folder "work\\eaexplorer.env"; $done = $false
  $lines = @(Get-Content $f | ForEach-Object { if ($_ -match "^$Key=") { $done = $true; "$Key=$Value" } else { $_ } })
  if (-not $done) { $lines += "$Key=$Value" }
  [IO.File]::WriteAllLines($f, $lines)
}
${[["EAX_HOSTNAME", A.kind === "server" ? A.hostname : ""], ["EAX_HTTP_PORT", A.http_port], ["EAX_HTTPS_PORT", A.https_port], ...fs].filter(([, v]) => v).map(([k, v]) => `Set-Setting ${k} ${pq(v)}`).join("\n")}
${fs.length ? `Step "4. The folders"\n${fs.map(([, v]) => `New-Item -ItemType Directory -Force ${pq(v)} | Out-Null`).join("\n")}\nEax "folders"` : ""}
${services.map((s) => `Eax "service ${s} off"`).join("\n")}
${A.passwords === "set" ? `Write-Host "Type the Super Admin's password (it goes into the settings, nowhere else):"\nEax "secrets set EAX_FIRST_ADMIN_PASSWORD"` : ""}

Step "5. The images (${pickedVersion()})"
Eax "images pull"

Step "6. Starting EA Explorer (the first start takes several minutes)"
Eax "up --wait-all"
${A.jenkins === "yes" ? 'Step "7. Jenkins"\nEax "jenkins up"' : ""}
Step "Done: the admin logins (save them in your password manager)"
Eax "logins --admins --yes"
${A.save_logins === "file" ? psSaveLogins(loginsFile(), A.logins_which, true) : ""}
Write-Host "The passwords again: .\\eax.cmd logins --admins   (every login: .\\eax.cmd logins). Test: .\\eax.cmd test smoke"`;
}

// a new server in the cloud, made with the cloud's own command-line tool; HOST is then its address
function cloudPart() {
  const n = A.cloud_name, reg = val("region"), size = val("size"), pub = A.ssh_pub;
  if (A.where === "aws") return `step "0. A new server in AWS (${reg}, ${size})"
command -v aws >/dev/null || stop "The AWS command-line tool is not installed here (https://aws.amazon.com/cli/), or not signed in (aws configure)."
export AWS_DEFAULT_REGION=${q(reg)}
PUB="\${HOME}/${pub.replace(/^~\//, "")}"
aws ec2 import-key-pair --key-name ${q(n)} --public-key-material "fileb://$PUB" >/dev/null 2>&1 || true
SG=$(aws ec2 create-security-group --group-name ${q(n)} --description "EA Explorer" --query GroupId --output text 2>/dev/null || aws ec2 describe-security-groups --group-names ${q(n)} --query 'SecurityGroups[0].GroupId' --output text)
for p in 22 80 443; do aws ec2 authorize-security-group-ingress --group-id "$SG" --protocol tcp --port $p --cidr 0.0.0.0/0 >/dev/null 2>&1 || true; done
AMI=$(aws ssm get-parameters --names /aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id --query 'Parameters[0].Value' --output text)
ID=$(aws ec2 run-instances --image-id "$AMI" --instance-type ${q(size)} --key-name ${q(n)} --security-group-ids "$SG" \\
  --block-device-mappings 'DeviceName=/dev/sda1,Ebs={VolumeSize=100,VolumeType=gp3}' \\
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=${n}}]' --query 'Instances[0].InstanceId' --output text)
aws ec2 wait instance-running --instance-ids "$ID"
HOST=$(aws ec2 describe-instances --instance-ids "$ID" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
echo "   the server: $ID at $HOST"
${A.cloud_db === "yes" ? `read -r -s -p "A password for the database's admin (kept by you; EA Explorer's own logins are made by prepare.sql): " DBPW; echo
aws rds create-db-instance --db-instance-identifier ${q(n + "-db")} --engine postgres --engine-version 16 --db-instance-class db.t4g.medium \\
  --allocated-storage 50 --master-username eaxmaster --master-user-password "$DBPW" --vpc-security-group-ids "$SG" --no-publicly-accessible >/dev/null
unset DBPW
aws rds wait db-instance-available --db-instance-identifier ${q(n + "-db")}
DB_HOST=$(aws rds describe-db-instances --db-instance-identifier ${q(n + "-db")} --query 'DBInstances[0].Endpoint.Address' --output text)
echo "   the database: $DB_HOST (allow port 5432 from the server's security group, then prepare it with deploy/external-db/prepare.sql)"` : ""}
until on_quiet true 2>/dev/null; do echo "   waiting for SSH..."; sleep 10; done
`;
  if (A.where === "azure") return `step "0. A new server in Azure (${reg}, ${size})"
command -v az >/dev/null || stop "The Azure command-line tool is not installed here (https://aka.ms/azure-cli), or not signed in (az login)."
az group create --name ${q(n)} --location ${q(reg)} >/dev/null
HOST=$(az vm create --resource-group ${q(n)} --name ${q(n)} --image Ubuntu2404 --size ${q(size)} --admin-username "$SSH_USER" \\
  --ssh-key-values ${q(pub)} --os-disk-size-gb 100 --public-ip-sku Standard --query publicIpAddress --output tsv)
az vm open-port --resource-group ${q(n)} --name ${q(n)} --port 80,443 --priority 1010 >/dev/null
echo "   the server: $HOST"
${A.cloud_db === "yes" ? `read -r -s -p "A password for the database's admin: " DBPW; echo
az postgres flexible-server create --resource-group ${q(n)} --name ${q(n + "-db")} --location ${q(reg)} --tier GeneralPurpose \\
  --sku-name Standard_D2ds_v5 --storage-size 64 --version 16 --admin-user eaxmaster --admin-password "$DBPW" --public-access "$HOST" >/dev/null
unset DBPW
DB_HOST=$(az postgres flexible-server show --resource-group ${q(n)} --name ${q(n + "-db")} --query fullyQualifiedDomainName --output tsv)
az postgres flexible-server parameter set --resource-group ${q(n)} --server-name ${q(n + "-db")} --name azure.extensions --value pgcrypto,pg_trgm,amcheck >/dev/null
echo "   the database: $DB_HOST (prepare it with deploy/external-db/prepare.sql)"` : ""}
until on_quiet true 2>/dev/null; do echo "   waiting for SSH..."; sleep 10; done
`;
  return `step "0. A new DigitalOcean droplet (${reg}, ${size})"
command -v doctl >/dev/null || stop "doctl is not installed here (https://docs.digitalocean.com/reference/doctl/), or not signed in (doctl auth init)."
KEY=$(doctl compute ssh-key import ${q(n)} --public-key-file "\${HOME}/${pub.replace(/^~\//, "")}" --format ID --no-header 2>/dev/null || doctl compute ssh-key list --format ID,Name --no-header | awk -v n=${q(n)} '$2==n {print $1; exit}')
HOST=$(doctl compute droplet create ${q(n)} --region ${q(reg)} --size ${q(size)} --image ubuntu-24-04-x64 --ssh-keys "$KEY" --wait --format PublicIPv4 --no-header)
echo "   the droplet: $HOST"
${A.cloud_db === "yes" ? `doctl databases create ${q(n + "-db")} --engine pg --version 16 --region ${q(reg)} --size db-s-2vcpu-4gb --num-nodes 1 --wait >/dev/null
DB_HOST=$(doctl databases list --format Name,Host --no-header | awk -v n=${q(n + "-db")} '$1==n {print $2}')
echo "   the database: $DB_HOST (add the droplet to its trusted sources, then prepare it with deploy/external-db/prepare.sql)"` : ""}
until on_quiet true 2>/dev/null; do echo "   waiting for SSH..."; sleep 10; done
`;
}

// ---------------------------------------------------------------- testing
function makeTest() {
  const how = A.runner === "jenkins" ? "through Jenkins' pipeline" : "with eax";
  const plan = [`Run the ${A.test} test ${how}${remote() ? " on " + A.ssh_host : ""}`, "Say where its report is"];
  const notes = A.test === "backup-restore" ? ["This test restores the whole installation twice: everyone is locked out while each restore runs (about an hour)."] : [];
  const cmd = `test ${A.test}`;
  return { title: `test a deployment (${A.test})`, plan, notes,
    sh: `step "The ${A.test} test"\n${eaxOrJenkins(cmd, "test", { what: A.test })}\n${A.runner === "jenkins" ? "" : `echo "Its report: in the screens (Self-test) and in $FOLDER/work/tests/."`}`,
    ps: `Step "The ${A.test} test"\nEax "${cmd}"` };
}

// ---------------------------------------------------------------- running it
function makeAdmin() {
  const t = ADMIN_TASKS().find((x) => x[0] === A.admin_task) || ADMIN_TASKS()[0];
  const user = A.admin_user || "USER";
  const plan = [t[3]], notes = [];
  let sh, ps, after = [];
  if (A.admin_task === "update") {     // one release at a time, the safe way (D982): eax upgrade, which asks
    plan.splice(0, 1, "eax upgrade: it asks the installed version and which test for the DR check and after",
      "The DR check on a copy, the upgrade to the next release only, then the test; a failed upgrade asks: roll back or leave; a failed test after it keeps the upgrade");
    notes.push("For the questions on this page instead, and the next release named, use the Upgrade tile.");
    sh = `step "Upgrade to the next release"\neax upgrade`;
    ps = `Step "Upgrade to the next release"\nPush-Location $Folder; try { & .\\eax.cmd upgrade } finally { Pop-Location }`;
  } else if (A.admin_task === "logins-file") {
    notes.push("Move the passwords into your password manager and delete the file. The installation's audit log keeps who looked and when.");
    sh = savesHere() ? `step "The passwords"\n${shSaveLogins(loginsFile(), A.logins_which)}` : `echo "The passwords are fetched next, over SSH."`;
    after = [psSaveLogins(loginsFile(), A.logins_which, false)];
    ps = psSaveLogins(loginsFile(), A.logins_which, true);
  } else if (A.admin_task === "backup-now") {
    sh = `step "A backup"\neax backup manual\nstep "Checking it"\neax check-backup latest`;
    ps = `Step "A backup"\nEax "backup manual"\nStep "Checking it"\nEax "check-backup latest"`;
  } else {
    let words = t[2];
    if (A.admin_task === "logins") words = A.logins_which === "all" ? "logins" : "logins --admins";
    const who = ["reset-password", "unlock", "mfa-off"].includes(A.admin_task);
    sh = `step ${q(t[1])}\neax ${words}${who ? " " + q(user) : ""}`;
    ps = `Step ${pq(t[1])}\nEax "${words}${who ? " " + user : ""}"`;
  }
  return { title: "admin: " + t[1], plan, notes, sh, ps, after };
}

// Docker's own commands; a container is found by its compose service name, whatever the project is called
function makeConsole() {
  const t = CONSOLE_TASKS().find((x) => x[0] === A.console_task) || CONSOLE_TASKS()[0];
  const s = A.service;
  const find = `$(docker ps -q --filter label=com.docker.compose.service=${s} | head -1)`;
  const c = {
    "status": `docker ps --filter label=com.docker.compose.project --format 'table {{.Names}}\\t{{.Status}}\\t{{.Image}}'; docker stats --no-stream --format 'table {{.Name}}\\t{{.CPUPerc}}\\t{{.MemUsage}}'`,
    "logs": `docker logs --tail 200 -f ${find}`,
    "restart-one": `docker restart ${find} && docker ps --filter label=com.docker.compose.service=${s} --format '{{.Names}}: {{.Status}}'`,
    "exec": `docker exec -it ${find} sh -c 'command -v bash >/dev/null && exec bash || exec sh'`,
    "inspect": `docker inspect ${find} --format '{{.Name}}  image {{.Config.Image}}  started {{.State.StartedAt}}  restarts {{.RestartCount}}  health {{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}{{range .Mounts}}  | {{.Source}} -> {{.Destination}}{{end}}'`,
    "disk": `df -h | grep -v -E 'tmpfs|overlay'; docker system df`,
    "stop-all": `cd $FOLDER && $EAX stop`,
    "start-all": `cd $FOLDER && $EAX up --wait-all`,
    "prune": `docker image prune -f`,
    "events": `docker events --filter label=com.docker.compose.project --format '{{.Time}} {{.Action}} {{.Actor.Attributes.name}}'`,
  }[A.console_task];
  const plan = [(remote() ? `Sign in to ${A.ssh_host || "the server"} over SSH, then: ` : "") + t[2]];
  const notes = A.console_task === "stop-all" ? ["Everyone is cut off until it is started again (the data is kept)."] : [];
  // $FOLDER and $EAX are this script's; the rest runs on the machine as it is
  const onServer = c.replace(/\$FOLDER/g, folder()).replace(/\$EAX/g, useContainer() ? "bash ./eax" : "bash ./eax.sh");
  const psCmd = onServer.replace(/\$\(docker ps -q --filter label=com\.docker\.compose\.service=(\w+) \| head -1\)/g, "(docker ps -q --filter label=com.docker.compose.service=$1 | Select-Object -First 1)")
    .replace(/^cd [^&]+&& (?:\.\/eax|bash \.\/eax\.sh) ([^\n]+)$/, 'Eax "$1"').replace("df -h | grep -v -E 'tmpfs|overlay'", "Get-PSDrive -PSProvider FileSystem");
  return { title: "Docker console: " + t[1], plan, notes, sh: `step ${q(t[1])}\non ${q(onServer)}`, ps: `Step ${pq(t[1])}\n${psCmd}` };
}

function makeShell() {
  const k = A.shell_kind;
  const plan = [{ folder: "A shell on the machine in EA Explorer's folder, docker and git there (exit leaves)",
    container: "Logged into eax's container (./eax shell): eax on the path, the machine's Docker reached (exit leaves)",
    api: "A shell inside the api container (exit leaves)", psql: "psql in the database container (\\q leaves)" }[k]];
  const notes = k === "psql" ? ["The database itself: read freely; change nothing unless support asked you to (take a backup first)."] : [];
  const c = { folder: `cd ${folder()} && echo 'EA Explorer: ./eax shell logs into eax, where eax help lists every command' && exec bash -l`,
    container: `cd ${folder()} && exec bash ./eax shell`,
    api: `exec docker exec -it $(docker ps -q --filter label=com.docker.compose.service=api | head -1) bash`,
    psql: `exec docker exec -it $(docker ps -q --filter label=com.docker.compose.service=db | head -1) psql -U postgres` }[k];
  const ps = { folder: `Set-Location $Folder; Write-Host "EA Explorer: .\\eax.cmd help lists every command"; powershell -NoExit`,
    container: `Write-Host "eax's own container is for Linux machines: on Windows, .\\eax.cmd in the folder does the same."; Set-Location $Folder; powershell -NoExit`,
    api: `docker exec -it (docker ps -q --filter label=com.docker.compose.service=api | Select-Object -First 1) bash`,
    psql: `docker exec -it (docker ps -q --filter label=com.docker.compose.service=db | Select-Object -First 1) psql -U postgres` }[k];
  return { title: "command shell (" + k + ")", plan, notes, sh: `step "The shell"\non ${q(c)}`, ps };
}

function makeJenkins() {
  const k = A.jenkins_task;
  const plan = { open: ["Start Jenkins and its agent if they are not running", "Show Jenkins' admin login",
                        ...(remote() ? ["Open a tunnel, so Jenkins on the server is at http://localhost:8088 here"] : []), "Open Jenkins in your browser"],
    start: ["Start Jenkins and its agent, and write the pipelines"], status: ["Whether Jenkins and its agent run, and the address"],
    pipelines: ["Write the pipelines again from the installed release's help"], stop: ["Stop Jenkins and its agent (the jobs' history is kept)"] }[k];
  const notes = k === "open" && remote() ? ["The tunnel stays open while the script runs: press Ctrl+C when you are done with Jenkins."] : [];
  const words = { start: "jenkins up", status: "jenkins status", pipelines: "jenkins pipelines", stop: "jenkins down" }[k];
  const browse = `(command -v xdg-open >/dev/null && xdg-open http://localhost:8088) || (command -v open >/dev/null && open http://localhost:8088) || echo "Open http://localhost:8088"`;
  const sh = k !== "open" ? `step "Jenkins"\neax ${words}` :
    `step "Jenkins"\non "cd $FOLDER && ($EAX jenkins status >/dev/null 2>&1 || $EAX jenkins up)"
step "Jenkins' admin login (in the list below)"
eax logins --admins --yes
${overSsh() ? `step "The tunnel: Jenkins at http://localhost:8088 here (Ctrl+C closes it)"\n(sleep 3; ${browse}) &\nssh "\${ssh_opts[@]}" -N -L 8088:127.0.0.1:8088 "$SSH_USER@$HOST"` : MODE === "server" ? "" : browse}`;
  const after = k === "open" ? [`Write-Host "The tunnel: Jenkins at http://localhost:8088 here (Ctrl+C closes it)" -ForegroundColor Cyan`,
    `Start-Job { Start-Sleep 3; Start-Process "http://localhost:8088" } | Out-Null`, `& ssh @Ssh -N -L 8088:127.0.0.1:8088 "$SshUser@$HostName"`] : [];
  const ps = k === "open" ? `Step "Jenkins"\nPush-Location $Folder; try { & .\\eax.cmd jenkins status *> $null; if ($LASTEXITCODE -ne 0) { Eax "jenkins up" } } finally { Pop-Location }\nEax "logins --admins --yes"\nStart-Process "http://localhost:8088"`
    : `Step "Jenkins"\nEax "${words}"`;
  return { title: "Jenkins: " + k, plan, notes, sh, ps, after };
}

// ---------------------------------------------------------------- backing up and recovering
function makeBackup() {
  const k = A.backup_kind, tag = A.backup_tag || "manual";
  const cmd = { infrastructure: `backup ${tag}`, application: `app-backup ${tag}`, model: `model-backup ${q(A.model)} ${tag}`, project: `project-backup ${q(A.project)} ${tag}` }[k];
  const job = { infrastructure: "backup", application: "app-backup", model: "model-backup", project: "project-backup" }[k];
  const params = { infrastructure: { arg0: tag }, application: { arg0: tag }, model: { arg0: A.model, arg1: tag }, project: { arg0: A.project, arg1: tag } }[k];
  const plan = [`Take ${({ infrastructure: "an infrastructure backup", application: "an application backup", model: "a backup of " + A.model, project: "a backup of " + A.project })[k]} (tag ${tag})`,
    "Check it (every zip, its fingerprint, what it holds)"];
  if (A.copy_to) plan.push(`Copy it to ${A.copy_to}`);
  const where = k === "infrastructure" ? "work/backups/infrastructure" : k === "application" ? "work/backups/application" : "work/backups/application/" + (k === "model" ? "models" : "projects");
  const toHere = A.copy_to && !A.copy_to.includes(":");
  const copy = !A.copy_to ? "" : (overSsh() && toHere) ? `mkdir -p ${q(A.copy_to)}\nscp "\${scp_opts[@]}" -r "$SSH_USER@$HOST:$FOLDER/${where}" ${q(A.copy_to)}`
    : (MODE === "server" && toHere) ? "" : `on "cd $FOLDER && cp -r ${where} ${q(A.copy_to)} 2>/dev/null || scp -r ${where} ${q(A.copy_to)}"`;
  const after = A.copy_to && toHere ? [`New-Item -ItemType Directory -Force ${pq(A.copy_to)} | Out-Null`, `& scp @Scp -r "$($SshUser)@$($HostName):$Folder/${where}" ${pq(A.copy_to)}`] : [];
  return { title: `back up (${k})`, plan, notes: [], after,
    sh: `step "The backup"\n${eaxOrJenkins(cmd, job, params)}\n${A.runner === "jenkins" ? "" : `step "Checking it"\neax check-backup latest`}\n${copy ? `step "Copying it off the machine"\n${copy}` : ""}`,
    ps: `Step "The backup"\nEax "${cmd.replace(/'/g, "")}"\nStep "Checking it"\nEax "check-backup latest"${A.copy_to ? `\nCopy-Item -Recurse (Join-Path $Folder "${where.replace(/\//g, "\\")}") ${pq(A.copy_to)}` : ""}` };
}

function makeRestore() {
  const k = A.restore_kind, mode = A.restore_mode === "over" ? "--over" : `--new ${q(A.new_name || "restored")}`;
  const cmd = { infrastructure: `restore ${A.restore_name} --what ${A.restore_what} --yes`, application: `restore-app ${A.restore_name} --yes`,
    model: `restore-model ${A.restore_name} ${A.restore_file} ${mode} --yes`, project: `restore-project ${q(A.project)} ${A.restore_file} ${mode} --yes` }[k];
  const job = { infrastructure: "restore", application: "restore-app", model: "restore-model", project: "restore-project" }[k];
  const plan = ["Check the backup before anything is touched", `Restore ${({ infrastructure: "the installation (" + A.restore_what + ")", application: "every model and project of the application backup", model: "the model " + (A.restore_mode === "over" ? "over itself" : "as a new model"), project: "the project " + (A.restore_mode === "over" ? "over itself" : "as a new project") })[k]} from ${A.restore_name}`,
    "A backup of the current state is taken first"];
  const notes = k === "infrastructure" ? ["Everyone is locked out (the maintenance page) while the installation is restored."] : [];
  const check = k === "infrastructure" ? "eax backups" : k === "application" ? `eax check-backup ${A.restore_name}` : `eax check-backup ${A.restore_file}`;
  return { title: `restore (${k})`, plan, notes,
    sh: `step "The backup"\n${A.runner === "jenkins" ? "" : check}\nread -r -p "Type RESTORE to restore: " OK; [ "$OK" = RESTORE ] || stop "Nothing restored."\nstep "Restoring"\n${eaxOrJenkins(cmd, job, { arg0: A.restore_name, CONFIRM: A.installation })}`,
    ps: `$ok = Read-Host "Type RESTORE to restore"; if ($ok -ne "RESTORE") { throw "Nothing restored." }\nStep "Restoring"\nEax "${cmd.replace(/'/g, "")}"` };
}

function makeDrill() {
  const dr = val("dr_folder"), tmp = val("temp_folder");
  const plan = ["Check the machine has room for a backup, its copy and the DR copy", "Take a backup and copy it out", "Shut the installation down (its data kept)",
    `Rebuild a DR copy in ${dr} from it, restore, sign in and compare`, ...(A.drill_smoke === "yes" ? ["Run the smoke test on the DR copy"] : []),
    "Leave the DR copy running for you to test; your installation stays stopped (they share the ports)"];
  const notes = ["Your installation is stopped during and after the drill. Back to it: eax stop in the DR folder, then eax up in the installation's folder."];
  return { title: "test DR (the restore drill)", plan, notes,
    sh: `step "The restore drill"\non "cd $FOLDER/dr && bash ./eax-drill.sh --install $FOLDER --dr ${q(dr)} --temp ${q(tmp)}${A.drill_smoke === "yes" ? " --smoke" : ""}"\necho "Its report: $FOLDER/work/tests/drill-*/report.md (with the recovery time)."`,
    ps: `Step "The restore drill"\nPush-Location (Join-Path $Folder "dr"); try { & .\\eax-drill.ps1 -Install $Folder -Dr ${pq(dr)} -Temp ${pq(tmp)}${A.drill_smoke === "yes" ? " -Smoke" : ""} } finally { Pop-Location }` };
}

// ---------------------------------------------------------------- upgrading (Release 22, D982)
// what the page can say about an upgrade from v: refused below 14.8.0, the next release, or already the newest
function upgradeSays(v) {
  const x = String(v || "").trim().replace(/^v/, "");
  if (!x) return `The newest release is ${latest()}.`;
  if (!vparts(x)) return "Write it as three numbers, such as 14.8.0.";
  if (vcmp(x, FLOOR) < 0) return `${x} is older than ${FLOOR}: it cannot be upgraded. Install ${latest()} new (Advanced install) and restore its backup there.`;
  const nxt = nextAfter(x);
  if (!nxt) return RELEASES_FROM === "github" ? `${x} is the newest release: nothing to upgrade to.` : `The next release after ${x} is found when the script runs.`;
  const left = RELEASES.filter((r) => vcmp(r, x) > 0).length;
  return `The next release after ${x} is <b>${esc(nxt)}</b>` + (left > 1 ? `; then run this again for each of the ${left - 1} after it, up to ${esc(latest())}.` : ", the newest.");
}

function makeUpgrade() {
  const frm = (A.up_from || "").trim().replace(/^v/, "") || "(the installed version)";
  const nxt = nextAfter(frm);
  const cmd = `upgrade --from ${frm} --dr-test ${A.up_dr_test} --test ${A.up_test}`;
  const plan = [`Check the installation reports ${frm} (it stops if not) and that ${frm} is 14.8.0 or newer`,
    nxt ? `Upgrade to ${nxt}, the next published release (only that one: one release at a time)` : "Find the next published release (only that one: one release at a time)",
    `The DR check: a backup, a DR copy restored beside the installation, the ${A.up_dr_test} test on it, the installation started again`,
    "The upgrade: its own backup, the maintenance page, the release's images, the database scripts in order, the version checked",
    `The ${A.up_test} test on the upgraded installation`,
    "If the upgrade itself fails: it asks, roll back (the backup taken before it) or leave it to look at",
    "If the test after the upgrade fails: the upgrade stays (never rolled back for that) and the findings are reported"];
  const notes = ["The installation is stopped while the DR copy is restored and tested (they share the ports), and shows the maintenance page while the database is upgraded.",
    "Several releases behind: run this again for each release, one after the other.",
    ...(A.up_dr_test === "full" || A.up_test === "full" ? ["A full test takes hours: keep the window open (or run it in Jenkins)."] : [])];
  if (vparts(frm) && vcmp(frm, FLOOR) < 0) notes.unshift(`${frm} is older than ${FLOOR} and cannot be upgraded: the script will stop. Install ${latest()} new and restore its backup there.`);
  if (vparts(frm) && RELEASES_FROM === "github" && !nxt && vcmp(frm, FLOOR) >= 0) notes.unshift(`${frm} is the newest release: there is nothing to upgrade to.`);
  return { title: `upgrade ${frm} to ${nxt || "the next release"}`, plan, notes,
    sh: `step "The upgrade (one release up)"\neax "${cmd}"\necho "Its report: $FOLDER/work/tests/upgrade-*/report.md"`,
    ps: `Step "The upgrade (one release up)"\nEax "${cmd}"\nWrite-Host "Its report: $Folder\\work\\tests\\upgrade-*\\report.md"` };
}

// AWS and Azure (Release 14.10, D995): the deploy repository at the release's tag on this computer, then eax-cloud
function makeCloud() {
  const c = A.cloud_kind, name = c === "aws" ? "AWS" : "Azure", dom = (A.cloud_domain || "").trim() || "eaexplorer.example.com";
  const dir = A.folder || (isWin() ? "C:\\EA-Explorer-Cloud" : "~/ea-explorer-cloud");
  let args = `${A.cloud_task} --cloud ${c}`;
  if (A.cloud_task === "deploy") args += ` --domain ${dom}${A.cloud_region ? " --region " + A.cloud_region : ""} --size ${A.cloud_size} --version ${pickedVersion()}${A.cloud_jenkins === "no" ? " --no-jenkins" : ""}`;
  if (A.cloud_task === "test") args += ` --${A.cloud_test}`;
  if (A.cloud_task === "upgrade") args += ` --dr-test ${A.up_dr_test} --test ${A.up_test}`;
  const plan = [`Get the deploy repository at v${pickedVersion()} into ${dir} (or use it when it is there)`,
    `Check Terraform and the ${c === "aws" ? "aws" : "az"} command line, and that you are signed in to ${name}`,
    ({ deploy: `Deploy EA Explorer to ${name} at https://${dom}: it shows what Terraform will make and asks YES first; then the setup, the containers started, the DNS records to add (run it again once they are there), the smoke test`,
       dns: "Print the DNS records to add at your DNS provider", status: "Show what runs", test: `The ${A.cloud_test} checks from here over the address, then the self-test inside the cloud; the report in work/tests`,
       backup: "A snapshot of the database, then EA Explorer's own backup on the file share, checked",
       upgrade: `One release up: the ${A.up_dr_test} test first, a database snapshot, the maintenance page, the release's images and files, its database scripts, then the ${A.up_test} test. A failed upgrade asks: roll back or leave it; a failed test after it never rolls back`,
       teardown: "Remove everything it made (it asks you to type the domain)" })[A.cloud_task]];
  const notes = ["You need Terraform 1.6 or later and the cloud's command line (aws, or az) on this computer, signed in (aws configure or aws sso login; az login).",
    "Terraform's state (it holds the passwords) is kept in work/cloud on this computer, readable by you only: keep it safe (guides/cloud.md: your own backend)."];
  const sh = `set -euo pipefail
DIR=${q(dir)}; DIR="\${DIR/#\\~/$HOME}"
command -v terraform >/dev/null || { echo "Terraform is not installed: https://developer.hashicorp.com/terraform/install"; exit 1; }
command -v ${c === "aws" ? "aws" : "az"} >/dev/null || { echo "The ${c === "aws" ? "aws" : "az"} command line is not installed (guides/cloud.md)."; exit 1; }
[ -d "$DIR/.git" ] || git clone --depth 1 --branch v${pickedVersion()} ${DEPLOY_REPO}.git "$DIR"
cd "$DIR"
./eax-cloud check --cloud ${c}
./eax-cloud ${args}`;
  const ps = `$ErrorActionPreference = "Stop"
$Dir = ${pq(dir)}
if (-not (Get-Command terraform -ErrorAction SilentlyContinue)) { throw "Terraform is not installed: https://developer.hashicorp.com/terraform/install" }
if (-not (Get-Command ${c === "aws" ? "aws" : "az"} -ErrorAction SilentlyContinue)) { throw "The ${c === "aws" ? "aws" : "az"} command line is not installed (guides\\cloud.md)." }
if (-not (Test-Path (Join-Path $Dir ".git"))) { git clone --depth 1 --branch v${pickedVersion()} ${DEPLOY_REPO}.git $Dir }
Set-Location $Dir
& .\\eax-cloud.ps1 check --cloud ${c}
& .\\eax-cloud.ps1 ${args}`;
  return { title: `${A.cloud_task} on ${name}`, plan, notes, sh, ps, whole: true };
}

function makePack() {
  const pack = val("pack_folder");
  const plan = [`Write a DR pack to ${pack} (the maintenance page on for a few minutes)`, "Check it (every file's checksum)"];
  if (A.copy_to) plan.push(`Copy it to ${A.copy_to}`);
  const notes = ["The pack holds every password and all the data: keep it safe, away from this machine (an encrypted disk, a vault)."];
  const toHere = A.copy_to && !A.copy_to.includes(":");
  const copy = !A.copy_to ? "" : (overSsh() && toHere) ? `mkdir -p ${q(A.copy_to)}\nscp "\${scp_opts[@]}" -r "$SSH_USER@$HOST:${pack}" ${q(A.copy_to)}` : (MODE === "server" && toHere) ? "" : `on "scp -r ${pack} ${q(A.copy_to)}"`;
  const after = A.copy_to && toHere ? [`New-Item -ItemType Directory -Force ${pq(A.copy_to)} | Out-Null`, `& scp @Scp -r "$($SshUser)@$($HostName):${pack}" ${pq(A.copy_to)}`] : [];
  return { title: "do DR (make a DR pack)", plan, notes, after,
    sh: `step "The DR pack"\n${eaxOrJenkins(`dr-pack ${q(pack)}`, "dr-pack", { arg0: pack })}\n${copy ? `step "Copying it off the machine"\n${copy}` : ""}`,
    ps: `Step "The DR pack"\nEax "dr-pack ${pack}"` };
}

function makeRecover() {
  const from = A.pack_from || "(where the pack is)";
  const plan = [remote() ? `Connect to the new machine ${A.ssh_host}` : "Work on this machine", "Check Docker (install it on Linux when missing)",
    `Copy the DR pack there from ${from}`, `Run the DR tool: check the pack, install the same release into ${folder()}, restore everything, compare with the pack's fingerprint, smoke test`];
  const notes = ["The new machine must use the same address as the old one (point its DNS name at the new machine) so sign-in and bookmarks keep working."];
  const before = [`& ssh @Ssh "$SshUser@$HostName" "rm -rf /tmp/ea-dr-pack && mkdir -p /tmp/ea-dr-pack"`, `& scp @Scp -r (Join-Path ${pq(from)} "*") "$($SshUser)@$($HostName):/tmp/ea-dr-pack/"`,
    `if ($LASTEXITCODE -ne 0) { throw "Could not copy the DR pack to the new machine." }`];
  const sh = `step "1. The machine"
on_quiet "command -v docker >/dev/null" || ${A.install_docker === "yes" ? `on "curl -fsSL https://get.docker.com | sudo sh && sudo usermod -aG docker \\$USER"` : `stop "Docker is not installed on the new machine."`}
step "2. The DR pack"
PACK=/tmp/ea-dr-pack
${overSsh() ? `on "rm -rf $PACK && mkdir -p $PACK"\nscp "\${scp_opts[@]}" -r ${q(from)}/. "$SSH_USER@$HOST:$PACK/"` : MODE === "server" ? "" : `PACK=${q(from)}`}
step "3. Recovering (it says each step; the report goes in the install folder's work/dr/)"
on "cd $PACK/dr && bash ./eax-dr.sh --pack .. --install $FOLDER"`;
  const ps = `Step "Recovering from the DR pack"\nPush-Location (Join-Path ${pq(from)} "dr"); try { & .\\eax-dr.ps1 -Pack .. -Install $Folder } finally { Pop-Location }`;
  return { title: "recover from DR on a new machine", plan, notes, sh, ps, before };
}

render();
void loadReleases();   // it catches its own errors: this page's own list of releases then (D1039)
