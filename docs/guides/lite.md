# EA Explorer Lite

EA Explorer for one person on their own Windows desktop: this computer only, no sign-in, a tray icon (D1078).

On screen: System Admin > Tools > Setup > Setup guides > EA Explorer Lite (the deploy page, the same as the deploy repository's: https://gauravvermaea.github.io/EA-Explorer-Deploy/), where you fill in your values and get every command ready to copy. On the machine: `eax setup lite`. In Jenkins: the `setup` pipeline with `lite`.

## Steps

### 1. The Lite install

On the deploy page, EA Explorer Lite: download ea-explorer-lite.cmd and double-click it. It finds Docker Desktop (or installs it from Docker's own installer), makes Lite's settings, gets the images, starts EA Explorer Lite, puts its tray app in the Start menu and opens the browser.

### 2. Or by hand

Docker Desktop running (Docker Compose 2.24.4 or later); Lite's settings: every password strong and random, never shown.

Windows (PowerShell):

```
.\eax init lite
```

Linux or macOS:

```
./eax.sh init lite
```

### 3. Start

The core first, then the rest; https://localhost/ opens with no sign-in.

Windows (PowerShell):

```
.\eax up --wait-all
```

Linux or macOS:

```
./eax.sh up --wait-all
```

### 4. Trust the certificate

The browser stops warning about Lite's own certificate.

Windows (PowerShell):

```
.\eax trust
```

Linux or macOS:

```
./eax.sh trust
```

### 5. Back it up

From the tray icon: Backup folder… (a OneDrive, Google Drive or Dropbox folder takes it off this computer), then Daily backup (the last 10 kept). Or now:

Windows (PowerShell):

```
.\eax backup
```

Linux or macOS:

```
./eax.sh backup
```
