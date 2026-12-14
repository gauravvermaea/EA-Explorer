#!/usr/bin/env bash
# The Lab's codespace (Release 19, D1171, D1174, D1177 to D1179, D1181, D1183, D1185, D1186, D1189): EA Explorer to try in the browser. Run by .devcontainer/lab/devcontainer.json:
#   bash lab/start.sh prepare     when the codespace is made: Docker, the Lab's config (eax init lab, once), its addresses
#   bash lab/start.sh background  at every start of the codespace: prepare, then EA Explorer started in the background,
#                                 so nothing waits for the editor (D1179: in a browser the editor may never connect)
#   bash lab/start.sh up          EA Explorer started here and now (what background runs); a second one while one runs
#                                 only says so
#   bash lab/start.sh watch       when the editor connects: the start-up shown as it happens, in a terminal
# EA Explorer opens as soon as its screens answer; Reports, Documents and the sample data come in behind it (D1186).
# ("create" and "start", the names before D1174, mean prepare.) Everything is also written to work/lab-start.log, so
# `gh codespace ssh` then `tail work/lab-start.log` shows it from your own machine.
# The config's passwords are made strong and random by eax and never shown; nothing here holds one.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p work
what="${1:-up}"
# The codespace's own steps (prepare, background) write only to the log file and let go of the codespace's output at
# once (D1181): a pipe to tee kept open behind a background start can hold the codespace's start-up, and with it the
# editor's and gh codespace ssh's connection. By hand (up, watch) it shows here too.
case "$what" in
  prepare|create|start|background) exec >>work/lab-start.log 2>&1 </dev/null ;;
  prebuild) exec > >(tee -a work/lab-start.log) 2>&1 </dev/null ;;
  *) exec > >(tee -a work/lab-start.log) 2>&1 ;;
esac
export EAX_NONINTERACTIVE=1
eax() { bash ./eaxpy.sh "$@"; }   # bash: a checkout from Windows may not keep it executable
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
  link_file
  echo "The Lab is prepared."
}

# The full link to this codespace's EA Explorer, in a file the editor opens at the start (D1191; owner, 14 Dec 2026,
# 15:35: "You can add the link ... in the read me or something on top"; "If possible just the full link is best"): the
# address is this codespace's own, so it is written here, in a file git ignores (OPEN-EA-EXPLORER.md, deploy .gitignore).
link_file() {
  local url
  url="$(screens_url)"
  {
    echo "# Your EA Explorer"
    echo
    echo "**Open it: [$url]($url)**"
    echo
    echo "$url"
    echo
    echo "It is ready about 10 minutes after the codespace is made (a minute or two when you come back to it). Open it"
    echo "before then and it says *Starting*, and turns into EA Explorer by itself. No sign-in: you are its one user, with"
    echo "full admin rights. More: lab/README.md."
  } > OPEN-EA-EXPLORER.md
}

# The editor first (D1177): starting EA Explorer (pulling, unpacking, the first start) takes every core and the disk,
# and the codespace's editor then loses its connection. Docker and everything it runs (the containers already up, and
# every one started from now on, which inherit it) get a lower processor and disk priority than the editor; they still
# have all the room the editor does not use. Best effort: without sudo it changes nothing.
calm_docker() {
  roots="$(pgrep -d ' ' -x 'dockerd|containerd' || true) $(pgrep -d ' ' -f containerd-shim || true)"
  [ -n "${roots// /}" ] || return 0
  pids=$(ps -eo pid=,ppid= | awk -v roots="$roots" '
    BEGIN { n = split(roots, r, " "); for (i = 1; i <= n; i++) s[r[i]] = 1 }
    { p[$1] = $2 }
    END { more = 1; while (more) { more = 0; for (x in p) if (!(x in s) && (p[x] in s)) { s[x] = 1; more = 1 } }
          for (x in s) printf "%s ", x }')
  # shellcheck disable=SC2086
  if sudo -n renice -n 10 -p $pids >/dev/null 2>&1; then
    # shellcheck disable=SC2086
    sudo -n ionice -c 2 -n 7 -p $pids >/dev/null 2>&1 || true
    echo "Docker runs below the editor's priority, so the editor stays connected while EA Explorer starts."
  fi
}

memory() {
  echo "-- memory now:"
  free -h || true
  docker stats --no-stream --format 'table {{.Name}}\t{{.MemUsage}}\t{{.CPUPerc}}' 2>/dev/null || true
}

up() {
  # one start at a time: the background one and one by hand never run together
  exec 9>work/lab-start.lock
  if ! flock -n 9; then echo "EA Explorer is already being started: tail -f work/lab-start.log shows how far."; return 0; fi
  prepare
  # the "starting" page until it is ready, whatever happens
  # no maintenance page of the Lab's own (D1186; owner, 14 Dec 2026, 10:53: "Remove the mantaiaince page form the
  # product when starting on codespace"): EA Explorer opens as soon as its screens answer, as on any installation;
  # Reports, Documents and the sample data come in behind it (amber in its status until they are up)
  rm -f work/proxy/maintenance
  echo
  echo "Starting EA Explorer. The first time takes 10 to 15 minutes: the images are fetched and the sample data loaded."
  echo "EA Explorer opens as soon as its screens answer; Reports, Documents and the sample data come in behind it."
  calm_docker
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

# Fetched ahead (D1185): run by onCreateCommand, so in a GitHub prebuild of the codespace (the repository's Settings,
# Codespaces, Set up prebuild) the images are already in the codespace a visitor gets, and the first start skips the
# several GB of downloads that starved the editor. No eax init here: every codespace still makes its own passwords
# when it starts (prepare). Without a prebuild it runs while the codespace is made, before the editor opens.
prebuild() {
  for _ in $(seq 1 60); do docker info >/dev/null 2>&1 && break; sleep 2; done
  docker info >/dev/null 2>&1 || { echo "Docker is not running yet: the images are fetched at the first start instead."; return 0; }
  echo "Fetching EA Explorer's images ahead of the first start..."
  eax images pull --missing || echo "Not every image was fetched now: the first start fetches the rest."
  for v in NGINX POSTGRES VALKEY MAYAN; do
    img=$(sed -n "s/^EAX_IMAGE_${v}=//p" deploy/templates/eaexplorer.lab.env | head -n 1)
    [ -n "$img" ] && { docker image inspect "$img" >/dev/null 2>&1 || docker pull -q "$img" || true; }
  done
  echo "Images fetched."
}

background() {
  prepare
  # a session of its own, every output closed: the codespace's step ends at once and nothing of it is held
  setsid -f bash lab/start.sh up </dev/null >/dev/null 2>&1
  echo "EA Explorer is starting in the background: it opens in its own tab; tail -f work/lab-start.log shows how far."
}

# EA Explorer answers (D1189): its API, through the front door, with anything but a 5xx (000: nothing answered)
ready() {
  local code
  code=$(curl -s -o /dev/null -w '%{http_code}' -m 5 http://localhost:8000/api/v1/heartbeat || true)
  [ -n "$code" ] && [ "$code" != "000" ] && [ "$code" -lt 500 ]
}

watch() {
  echo "EA Explorer starts by itself; this shows how far it has got (Ctrl+C stops watching, not EA Explorer)."
  touch work/lab-start.log
  tail -n 40 -f work/lab-start.log &
  # open EA Explorer's tab for the person as soon as EA Explorer answers (D1183): the port is forwarded from the
  # start (forwardPorts), so GitHub's own "open when it starts" never fires; the editor's terminals have a $BROWSER
  # that opens a tab in the person's own browser. Only when the API answers (anything but a 5xx, the same test as the
  # front door's page), never when only the front door does (D1189: its 502 page was the tab the person saw).
  if [ -n "${BROWSER:-}" ] && [ -n "${CODESPACE_NAME:-}" ]; then
    for _ in $(seq 1 360); do
      if ready; then
        echo; echo "Opening EA Explorer: $(screens_url) (if no tab opens: the Ports tab, EA Explorer (open this))"
        "$BROWSER" "$(screens_url)" >/dev/null 2>&1 || true
        break
      fi
      sleep 5
    done
  fi
  wait
}

case "$what" in
  prepare|create|start) prepare ;;
  prebuild) prebuild ;;
  background) background ;;
  up) up ;;
  watch) watch ;;
  *) echo "Usage: bash lab/start.sh prebuild|prepare|background|up|watch"; exit 2 ;;
esac
