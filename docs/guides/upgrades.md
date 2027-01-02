# Upgrades and rollbacks

A new release put in, and taken back out if needed.

On screen: System Admin > Tools > Setup > Setup guides > Upgrades and rollbacks (the deploy page, the same as the deploy repository's: https://gauravvermaea.github.io/EA-Explorer-Deploy/), where you fill in your values and get every command ready to copy. On the machine: `eax setup upgrades` with `--set KEY=VALUE` for each value. In Jenkins: the `setup` pipeline with `upgrades`.

## Your values

| Value | What it is | For example |
|---|---|---|
| `<VERSION>` | The version this installation runs now (step 1 shows it) | `17.1.1` |

## Steps

### 1. Your version

The version this installation runs, the update running or planned, and the history.

Windows (PowerShell):

```
.\eax update --status
```

Linux or macOS:

```
./eax.sh update --status
```

### 2. A backup first

Taken by the upgrade itself too; one now marks the moment before.

Windows (PowerShell):

```
.\eax backup
```

Linux or macOS:

```
./eax.sh backup
```

### 3. Upgrade one release

From `<VERSION>` (what this installation runs now, read by the upgrade itself) to the next published release only: a full backup; the DR check (a copy restored beside this installation and tested); the upgrade (the new images pulled before anything stops, the release's database scripts, every container, the settings merged); then the test you chose. --from is only a check: plain eax upgrade reads the version itself, with both tests smoke, and asks only YES. A failed step stops and asks: roll back, or leave it to look at. The report: work/tests/upgrade-<time>/report.md.

Windows (PowerShell):

```
.\eax upgrade --from <VERSION> --dr-test smoke --test smoke
```

Linux or macOS:

```
./eax.sh upgrade --from <VERSION> --dr-test smoke --test smoke
```

### 4. Several releases behind

One release at a time, never skipping one: `eax upgrade latest` goes through each release after `<VERSION>` in turn up to the newest (the DR check once, each release's upgrade with its own backup and check, then the test once); or step 3 again for each release, each time from the version just reached. Nothing older than 14.8.0 can be upgraded.

### 5. On Linux, from 19.6.1 or earlier

Those releases keep their backup's copy of the config file where only root can read it, so their own DR check before the upgrade stops with Permission denied (D1383, D1399), and 19.6.0 also leaves root's files that 19.6.1's start refuses (D1398). Once, at a terminal: `./eax.sh setup-groups` (it asks for the sudo password), then this one upgrade as root, `sudo ./eax.sh upgrade --from <VERSION> --dr-test smoke --test smoke`, then `./eax.sh setup-groups` again so the folders are shared as EA Explorer keeps them. From 19.6.2 on, the upgrade runs as in step 3. Windows and macOS need none of this.

### 6. With no internet: from a release pack

A release pack made on a machine with internet and copied here (the Release packs guide): `eax upgrade --pack <the pack's folder>` checks it, makes sure it is the next release after `<VERSION>`, loads its images and uses its files; the same DR check, upgrade and test, nothing downloaded (an installation made from the deploy repository).

### 7. Roll back if needed

The release before: its code and its pre-upgrade backup put back. Work done since the upgrade is lost; the state you leave is backed up first and kept.

Windows (PowerShell):

```
.\eax rollback
```

Linux or macOS:

```
./eax.sh rollback
```

### 8. Never one container at a time

Every container's version, PostgreSQL's too, changes only with a release and only through this upgrade: never an image pulled, replaced or upgraded by hand. A release that needs a new major PostgreSQL version moves the data as part of its own upgrade (D1155).
