# Release packs: install and upgrade with no internet

A release whole in one folder (its files and every image), made where there is internet and used where there is none (D1196).

On screen: System Admin > Tools > Setup > Setup guides > Release packs: install and upgrade with no internet (the deploy page, the same as the deploy repository's: https://gauravvermaea.github.io/EA-Explorer-Deploy/), where you fill in your values and get every command ready to copy. On the machine: `eax setup release-packs` with `--set KEY=VALUE` for each value. In Jenkins: the `setup` pipeline with `release-packs`.

## Your values

| Value | What it is | For example |
|---|---|---|
| `<RPACKS>` | The folder the release pack is made in | `D:/packs` |
| `<RELEASE>` | The release to pack (latest: the newest) | `19.5.0` |
| `<RPACK>` | The release pack's folder | `D:/packs/eax-release-19.5.0` |
| `<INSTALL>` | The folder EA Explorer is put in on the new machine | `C:/EA-Explorer` |

## Steps

### 1. Make the pack (with internet)

On any machine with EA Explorer and internet: the release's deploy files from GitHub, every image it runs (ours and the others: PostgreSQL, Keycloak, Valkey, nginx, Mayan), its notes and a checksum for every file, into `<RPACKS>`/eax-release-`<RELEASE>`; several GB. Made on Windows it also holds eax's tools for Windows (uv and its Python). latest packs the newest release.

Windows (PowerShell):

```
.\eax release-pack make <RELEASE> --out <RPACKS>
```

Linux or macOS:

```
./eax.sh release-pack make <RELEASE> --out <RPACKS>
```

### 2. Copy it across and check it

Copy the whole folder (a USB drive, a share). On the machine without internet, every file is checked against its checksum.

Windows (PowerShell):

```
.\eax release-pack check <RPACK>
```

Linux or macOS:

```
./eax.sh release-pack check <RPACK>
```

### 3. Install from it

A new installation in an empty folder (`<INSTALL>`): the files copied, the images loaded, the settings made, EA Explorer started, the admin passwords shown. With nothing of EA Explorer on the machine yet, run the pack's own install.ps1 (Windows: -To `<INSTALL>`) or install.sh (Linux: --to `<INSTALL>` server) instead. Docker must be installed first.

Windows (PowerShell):

```
.\eax release-pack install <RPACK> --to <INSTALL>
```

Linux or macOS:

```
./eax.sh release-pack install <RPACK> --to <INSTALL>
```

### 4. Upgrade from it

An installation one release behind the pack: checked, its images loaded, then the DR check, the upgrade and the smoke test, nothing downloaded. One pack is one release: two releases behind needs two packs, one after the other.

Windows (PowerShell):

```
.\eax upgrade --pack <RPACK>
```

Linux or macOS:

```
./eax.sh upgrade --pack <RPACK>
```

### 5. Keep the packs

Keep each release's pack: a DR copy and a rollback use the images of the release before, which stay in Docker.
