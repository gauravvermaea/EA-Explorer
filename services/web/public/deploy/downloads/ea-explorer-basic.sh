#!/usr/bin/env bash
# EA Explorer 19.6.0: the basic install on this computer (the laptop setup, no questions). Run: bash ea-explorer-basic.sh
# Written by the deploy page; it holds no password.
set -euo pipefail
# --silent [folder] [--test] (eax test release, D980; a script of your own): no question, no browser, the passwords not
# shown; --test runs the smoke test at the end (no test runs unless asked: owner, 30 Nov 2026, 13:22, D1017); the exit
# code 0 when everything asked for passed, 1 when anything stopped it
SILENT=""; [ "${1:-}" = "--silent" ] && { SILENT=1; shift; }
FOLDER="${1:-$HOME/ea-explorer}"
TEST=""; for a in "$@"; do [ "$a" = "--test" ] && TEST=1; done
[ "$FOLDER" = "--test" ] && FOLDER="$HOME/ea-explorer"
TARBALL="https://github.com/gauravvermaea/EA-Explorer-Deploy/archive/refs/tags/v19.6.0.tar.gz"   # this release exactly (D986)
MAIN="https://github.com/gauravvermaea/EA-Explorer-Deploy/archive/refs/heads/main.tar.gz"                  # only when the release is not tagged there
step() { printf '\n\033[36m== %s\033[0m\n' "$*"; }
stop() { printf '\033[31mSTOPPED: %s\033[0m\n' "$*"; exit 1; }
OS="$(uname -s)"

step "1 of 7: this computer"
if [ "$OS" = Linux ]; then
  mem=$(awk '/MemTotal/ {print int($2/1048576)}' /proc/meminfo)
else
  mem=$(( $(sysctl -n hw.memsize) / 1073741824 ))
fi
free=$(df -Pk "$HOME" | awk 'NR==2 {print int($4/1048576)}')
echo "   memory: $mem GB   free disk: $free GB"
[ "$mem" -ge 15 ] || echo "   warn: 16 GB of memory or more is advised"
[ "$free" -ge 30 ] || stop "only $free GB free: EA Explorer needs about 30 GB."
command -v curl >/dev/null || stop "curl is missing: install it (sudo apt install curl, or your system's way) and run this again."

step "2 of 7: Docker"
if ! command -v docker >/dev/null; then
  if [ "$OS" = Linux ]; then
    echo "Docker is missing: installing it with Docker's own installer (it asks for your password)..."
    curl -fsSL https://get.docker.com | sudo sh
    sudo usermod -aG docker "$USER"
  elif command -v brew >/dev/null; then
    echo "Docker Desktop is missing: installing it with Homebrew..."
    brew install --cask docker
    open -a Docker
  else
    stop "Docker Desktop is needed: https://docs.docker.com/desktop/setup/install/mac-install/ (install it, start it, run this again)."
  fi
fi
# docker(): Docker, through sudo until the docker group applies (a new sign-in)
if docker info >/dev/null 2>&1; then D=""; elif [ "$OS" = Linux ] && sudo docker info >/dev/null 2>&1; then D="sudo -E"; else
  [ "$OS" = Linux ] && { sudo systemctl start docker 2>/dev/null || true; D="sudo -E"; } || { open -a Docker 2>/dev/null || true; D=""; }
  for i in $(seq 1 60); do $D docker info >/dev/null 2>&1 && break; sleep 3; done
  $D docker info >/dev/null 2>&1 || stop "Docker does not answer: start it and run this again."
fi
$D docker compose version >/dev/null 2>&1 || stop "Docker Compose is missing (the docker-compose-plugin package)."
echo "   Docker is running."
# another EA Explorer here (a developer's copy, an earlier install) holds the ports: it is never touched, only named
others=$($D docker ps --filter label=com.docker.compose.project --format '{{.Label "com.docker.compose.project"}}' 2>/dev/null | grep '^eaexplorer' | grep -vx -e eaexplorer-basic -e eaexplorer-release-test | grep -v -- '-jenkins$' | sort -u | tr '\n' ' ' || true)
[ -z "$others" ] || stop "another EA Explorer is running on this computer (Docker project $others). Stop it first (eax stop in its folder), then run this again. It is not touched."

step "3 of 7: getting EA Explorer"
if [ ! -f "$FOLDER/eax" ]; then
  mkdir -p "$FOLDER"
  got=$(mktemp)
  curl -fsSL "$TARBALL" -o "$got" || { echo "   v19.6.0 is not tagged in the deploy repository: taking its newest (main)"; curl -fsSL "$MAIN" -o "$got"; } || stop "EA Explorer could not be downloaded"
  tar -xzf "$got" --strip-components=1 -C "$FOLDER"; rm -f "$got"
else
  echo "   already here: $FOLDER"
fi
cd "$FOLDER"
export EAX_NONINTERACTIVE=1 EAX_NO_BROWSER=1
# a Docker project of its own, so it never shares a database with another EA Explorer on this computer
mkdir -p work; [ -f work/compose-project ] || echo eaexplorer-basic > work/compose-project

step "4 of 7: the settings (laptop)"
[ -f work/eaexplorer.env ] && echo "   kept: the settings are already there" || $D bash ./eax init laptop --password

step "5 of 7: the images (the first time takes a while)"
$D bash ./eax images pull --missing $([ -n "$TEST" ] && echo --with-tests)   # the test runner for --test (D1197)

step "6 of 7: starting EA Explorer (several minutes)"
$D bash ./eax up --wait-all
[ -n "$D" ] && sudo chown -R "$USER" "$FOLDER" 2>/dev/null || true

SMOKE=""
if [ -n "$TEST" ]; then
  step "7 of 7: the smoke test (a few minutes)"
  if $D bash ./eax test smoke; then SMOKE=0; echo "   the smoke test passed"; else SMOKE=1; echo "   the smoke test found a problem: its report is in $FOLDER/work/tests (and on the Self-test screen)"; fi
else
  step "7 of 7: no test run (run the smoke test when you want: System admin > Self-test, or ./eax test)"
fi
if [ -n "$SILENT" ]; then
  $D bash ./eax url || true
  case "$SMOKE" in
    0) echo "READY: the smoke test passed. The passwords: cd $FOLDER && ./eax shell, then eax logins" ;;
    1) echo "READY, but the smoke test failed" ;;
    *) echo "READY (no test run; add --test for the smoke test). The passwords: cd $FOLDER && ./eax shell, then eax logins" ;;
  esac
  exit "${SMOKE:-0}"
fi

URL=$($D bash ./eax url 2>/dev/null | sed -E 's/\x1b\[[0-9;]*[A-Za-z]//g' | grep -oE 'https?://localhost[^ ,)]*' | head -1 || true)
URL="${URL:-https://localhost}"
printf '\n\033[32mEA Explorer is running at %s\033[0m\n\nSign in with these (laptop passwords: for trying it out only):\n\n' "$URL"
$D bash ./eax logins
cat <<TEXT

Later: log into eax's container, then give it commands:
  cd $FOLDER && ./eax shell          (the prompt says eax:; exit leaves)
  eax stop    eax up    eax logins    eax status    eax help
If the browser warns about the certificate: eax trust (once), in the container.
TEXT
(command -v xdg-open >/dev/null && xdg-open "$URL" >/dev/null 2>&1) || (command -v open >/dev/null && open "$URL") || true

printf '\nRun the full test now? It tests everything, backups and DR included, and takes a few hours. [y/N] '
read -r ANSWER || ANSWER=n
case "$ANSWER" in
  y|Y|yes|YES) $D bash ./eax test full ;;
  *) echo "Later: cd $FOLDER && ./eax shell, then eax test full" ;;
esac
