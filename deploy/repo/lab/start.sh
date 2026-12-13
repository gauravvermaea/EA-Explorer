#!/usr/bin/env bash
# The Lab's codespace (Release 19, D1171, D1174): EA Explorer to try in the browser. Run by .devcontainer/lab/devcontainer.json:
#   bash lab/start.sh prepare   when the codespace is made and at each start: Docker, the Lab's config (eax init lab,
#                               once) and the codespace's addresses; quick, so the editor is never held up
#   bash lab/start.sh up        when the editor connects, in a terminal you can see: EA Explorer started, each step
#                               shown, and the memory in use; again on a later connect it only checks it is up
# ("create" and "start", the names before D1174, mean prepare.) Everything is also written to work/lab-start.log, so
# `gh codespace ssh` then `tail work/lab-start.log` shows it from your own machine.
# The config's passwords are made strong and random by eax and never shown; nothing here holds one.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p work
exec > >(tee -a work/lab-start.log) 2>&1
export EAX_NONINTERACTIVE=1
eax() { bash ./eaxpy.sh "$@"; }   # bash: a checkout from Windows may not keep it executable
what="${1:-up}"
echo "== $(date -u '+%Y-%m-%d %H:%M:%S') UTC: lab/start.sh ${what}"

screens_url() {
  if [ -n "${CODESPACE_NAME:-}" ]; then
    echo "https://${CODESPACE_NAME}-8000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  else
    echo "http://localhost:8000"
  fi
}

prepare() {
  # Docker in the codespace takes a moment to start
  for _ in $(seq 1 60); do docker info >/dev/null 2>&1 && break; sleep 2; done
  docker info >/dev/null 2>&1 || { echo "Docker is not running in this codespace: rebuild the codespace."; exit 1; }
  [ -f work/eaexplorer.env ] || eax init lab
  # the codespace's own addresses (GitHub's https, private to you): the screens, Reports and Documents
  if [ -n "${CODESPACE_NAME:-}" ]; then
    domain="${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
    sed -i -e "s#^EAX_LAB_SCREENS_URL=.*#EAX_LAB_SCREENS_URL=https://${CODESPACE_NAME}-8000.${domain}#" \
           -e "s#^EAX_LAB_REPORTS_URL=.*#EAX_LAB_REPORTS_URL=https://${CODESPACE_NAME}-8001.${domain}#" \
           -e "s#^EAX_LAB_DOCS_URL=.*#EAX_LAB_DOCS_URL=https://${CODESPACE_NAME}-8002.${domain}#" work/eaexplorer.env
  fi
  echo "The Lab is prepared. EA Explorer starts in a terminal when the editor connects."
}

memory() {
  echo "-- memory now:"
  free -h || true
  docker stats --no-stream --format 'table {{.Name}}\t{{.MemUsage}}\t{{.CPUPerc}}' 2>/dev/null || true
}

up() {
  prepare
  echo
  echo "Starting EA Explorer. The first time takes 10 to 15 minutes: the images are fetched and the sample data loaded."
  echo "Leave this terminal open; each step shows here."
  memory
  started=$(date +%s)
  if eax up --wait-all; then
    took=$(( ($(date +%s) - started) / 60 ))
    memory
    echo
    echo "EA Explorer is ready (${took} min): $(screens_url)"
    echo "The Ports tab has it too: EA Explorer (8000), Reports (8001) and Documents (8002). See lab/README.md."
    echo "When you are done, delete this codespace on GitHub: it keeps using your free storage until you do."
  else
    memory
    echo
    echo "EA Explorer did not start. What happened is above and in work/lab-start.log; the containers: docker ps -a"
    exit 1
  fi
}

case "$what" in
  prepare|create|start) prepare ;;
  up) up ;;
  *) echo "Usage: bash lab/start.sh prepare|up"; exit 2 ;;
esac
