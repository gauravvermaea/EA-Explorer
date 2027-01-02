#!/usr/bin/env bash
# EA Explorer helper (Linux and macOS). Windows: use eax.ps1.  Run ./eax.sh help for every command.
#
# Everything local lives in the work folder, which is never committed: the config file
# (work/eaexplorer.env), the logs (work/logs) and laptop data (work/data: backups, imports, exports, tls).
set -euo pipefail
cd "$(dirname "$0")"
EAX_ARGS=("$@")      # as typed: run again with the operators' group, when it is new to this session (D1373)
# the host user's group: the setup step shares the backups, imports and exports with it and the API only (D1371)
export EAX_HOST_GID="${EAX_HOST_GID:-$(id -g)}"
WORK_DIR=work
ENV_FILE=work/eaexplorer.env
# work/compose-project: this installation's own Docker name (R5.6-B2: a DR copy beside the original keeps its own
# containers and volumes); not in the config file, so a restore never changes it
if [ -f work/compose-project ]; then COMPOSE_PROJECT_NAME=$(head -n 1 work/compose-project | tr -d '[:space:]'); export COMPOSE_PROJECT_NAME; fi
LOG_DIR=work/logs
STAMP=$(date +%Y%m%d-%H%M%S)
LOG=""
# --no-color anywhere: plain text (R2.10); colour only on a terminal, never with NO_COLOR or CI set, never when piped
_plain=""
_args=()
for _a in "$@"; do if [ "$_a" = --no-color ]; then _plain=1; else _args+=("$_a"); fi; done
set -- ${_args[@]+"${_args[@]}"}
C_RED=""; C_GREEN=""; C_YELLOW=""; C_CYAN=""; C_GREY=""; C_OFF=""
if [ -z "$_plain" ] && [ -t 1 ] && [ -z "${NO_COLOR:-}" ] && [ -z "${EAX_NO_COLOR:-}" ] && [ -z "${CI:-}" ]; then
  C_RED=$'\033[31m'; C_GREEN=$'\033[32m'; C_YELLOW=$'\033[33m'; C_CYAN=$'\033[36m'; C_GREY=$'\033[90m'; C_OFF=$'\033[0m'
fi
err()     { printf '%s\n' "${C_RED}ERROR: $*${C_OFF}"; }
# What a container (root) left in work/ and logs/ given back to this user, through Docker, so no sudo is asked (D1390,
# D1398). On Linux only; never work/backups (the backup container's and the API's, set by setup-groups) and, unless
# "all" is given (the clean commands, which delete it anyway), never work/data (the containers' own data folders).
# An older release's helper ran as root and left them root's: 19.6.0 to 19.6.1 on the server, 1 Jan 2027, did not start.
hand_back_root() {
  [ "$(uname -s)" = Linux ] || return 0
  local skip="! -path '/i/work/backups' ! -path '/i/work/backups/*'"
  [ "${1:-}" = all ] || skip="$skip ! -path '/i/work/data' ! -path '/i/work/data/*'"
  local dirs="" d
  for d in "$WORK_DIR" logs; do [ -d "$d" ] && dirs="$dirs /i/$d"; done
  [ -n "$dirs" ] || return 0
  docker run --rm -v "$(pwd):/i" --entrypoint sh "${EAX_IMAGE_POSTGRES:-postgres:17-alpine}" \
    -c "find $dirs -xdev -user 0 $skip -exec chown -h $(id -u):$(id -g) {} +" >/dev/null 2>&1 || true
}
warn()    { printf '%s\n' "${C_YELLOW}$*${C_OFF}"; }
ok()      { printf '%s\n' "${C_GREEN}$*${C_OFF}"; }
heading() { printf '%s\n' "${C_CYAN}$*${C_OFF}"; }
# each `docker compose ps` line in its state's colour (the same rule as eaxcli/core.py state_colour)
colour_status() {
  local first=1 line low c
  while IFS= read -r line; do
    if [ -n "$first" ]; then printf '%s\n' "$line"; first=""; continue; fi
    low=$(printf '%s' "$line" | tr '[:upper:]' '[:lower:]'); c=""
    case "$low" in
      *setup*"exited (0"*|*reports-init*"exited (0"*) c=$C_GREY ;;
      *unhealthy*|*" dead"*|*restarting*|*oomkilled*) c=$C_RED ;;
      *"exited (0"*) c=$C_GREY ;;
      *exited*) c=$C_RED ;;
      *"health: starting"*|*starting*|*created*|*paused*|*removing*) c=$C_YELLOW ;;
      *"up "*|*running*|*"(healthy)"*) c=$C_GREEN ;;
    esac
    printf '%s\n' "${c}${line}${c:+$C_OFF}"
  done
}
# no command on a terminal: the full screen (R3.1; it falls back to the numbered menu, R2.29); piped or in a script:
# the help, as before
if [ "$#" -eq 0 ]; then if [ -t 0 ]; then set -- screen; else set -- help; fi; fi
CMD="${1:-help}"
# <command> --help (or -h, /?): the help of that command
if [ "$CMD" != help ] && [ "$CMD" != -h ] && [ "$CMD" != --help ]; then
  for _a in "${@:2}"; do case "$_a" in --help|-h|/\?) CMD=help; set -- help "$1"; break ;; esac; done
fi
[ "$CMD" = run ] && CMD=up   # run: the everyday start, the same as up
[ "$CMD" = stop ] && CMD=down   # stop: the same as down (the data is kept)
# --wait-all (up, run, debug and the clean-* commands): start everything and wait until all of it is up, the sample data
# loaded too; without it the core starts first and the rest in the background (D255)
WAIT_ALL=""
_args=()
for _a in "$@"; do if [ "$_a" = --wait-all ]; then WAIT_ALL=1; else _args+=("$_a"); fi; done
set -- "${_args[@]}"

# ------------------------------------------------------------------ the operators' group (D1372)
# The backups, imports and exports are the API's and one group's (2770, D1371); on Linux that group is eax-operators
# (EAX_OPERATORS_GROUP), so everyone who operates EA Explorer here may read and replace the backups and nobody else may.
# D1373 (owner, 31 Dec 2026, 09:03: "have eax setup-groups as a command that we need to run and create groups before we
# do this. If this has not been done it will stop this way clean restart can run in background"): ./eax.sh setup-groups,
# once, at a terminal, makes the group, puts this user in it and sets the folders right (sudo, its password asked there).
# The commands that start EA Explorer only check, never ask anything, and stop when it has not been done (where sudo asks
# no password, as in a Codespace, they do it themselves). A member whose session does not have the group yet (just
# added) runs the same command again with it at once (sg: no password, no log-out), so nohup runs work too.
# EAX_OPERATORS_GROUP=off: no group (the backups stay this user's own group's).
EAX_OPERATORS_GROUP="${EAX_OPERATORS_GROUP:-eax-operators}"
operators_starting() {   # the commands that set EA Explorer up or start it
  case "$CMD" in init|up|clean-restart|clean-restart-full-test|clean-full-test|clean-up|restart) return 0 ;; esac
  return 1
}
operators_here() {       # whether this computer has operators' groups at all: Linux, not root, not turned off, and
  # not inside eax's own container (the deploy repository's ./eax, EAX_HOST_USER): the host's groups are not seen there
  # and the folders stay the host user's own group's, as before (D1375; the release test, 31 Dec 2026)
  [ "$EAX_OPERATORS_GROUP" != off ] && [ -z "${EAX_HOST_USER:-}" ] && [ "$(uname -s)" = Linux ] \
    && command -v getent >/dev/null 2>&1 && [ "$(id -u)" -ne 0 ]
}
operators_member() {     # this user is in the group (in /etc/group, whether or not this session has it yet)
  getent group "$EAX_OPERATORS_GROUP" | cut -d: -f4 | tr ',' '\n' | grep -qx "$(id -un)" \
    || id -nG "$(id -un)" | tr ' ' '\n' | grep -qx "$EAX_OPERATORS_GROUP"
}
operators_make() {       # the group made and this user put in it; $1: sudo or "sudo -n"; whether it worked
  local s=$1 g=$EAX_OPERATORS_GROUP
  getent group "$g" >/dev/null 2>&1 || $s groupadd "$g" >/dev/null 2>&1 || return 1
  operators_member || $s usermod -aG "$g" "$(id -un)" >/dev/null 2>&1 || return 1
  getent group "$g" >/dev/null 2>&1 && operators_member
}
operators_group() {      # the check on the commands that start EA Explorer (and the share with the group, D1372)
  operators_here || return 0
  operators_starting || return 0
  local g=$EAX_OPERATORS_GROUP gid
  if ! getent group "$g" >/dev/null 2>&1 || ! operators_member; then
    operators_make "sudo -n" || {      # only where sudo asks no password (a Codespace): never a prompt here
      err "$CMD did not start: this computer is not set up for EA Explorer's operators yet (the group $g, D1373)."
      echo "  Run once, at a terminal (sudo asks for your password): ./eax.sh setup-groups"
      echo "  then this again (it may then run in the background, nohup too)."
      exit 1; }
  fi
  gid=$(getent group "$g" 2>/dev/null | cut -d: -f3)
  [ -n "$gid" ] || return 0
  if id -G | tr ' ' '\n' | grep -qx "$gid"; then
    export EAX_HOST_GID="$gid"      # the folders shared with the operators (unless EAX_SHARED_GID says otherwise)
  elif [ -z "${EAX_OPERATORS_SG:-}" ] && command -v sg >/dev/null 2>&1; then
    # in the group, but not this session yet: the same command again with the group, at once (once: EAX_OPERATORS_SG)
    export EAX_OPERATORS_SG=1
    exec sg "$g" -c "$(printf '%q ' "$BASH" "$0" ${EAX_ARGS[@]+"${EAX_ARGS[@]}"})"
  else
    warn "$(id -un) is in $g from the next log-in (or now, in this window: newgrp $g); until then the backups stay $(id -un)'s own group's."
  fi
}
setup_groups() {         # ./eax.sh setup-groups (D1373): once, at a terminal
  if ! operators_here; then
    echo "Nothing to set up here: operators' groups are for Linux, as a user other than root (EAX_OPERATORS_GROUP=$EAX_OPERATORS_GROUP)."
    return 0
  fi
  local g=$EAX_OPERATORS_GROUP gid
  echo "EA Explorer's operators here are the group $g: it is made, you ($(id -un)) are put in it and the folders are set right."
  echo "sudo may ask for your password."
  operators_make sudo || { err "The group $g could not be made, or $(id -un) put in it (sudo above)."; return 1; }
  echo "The group $g: ok, $(id -un) is in it."
  gid=$(getent group "$g" | cut -d: -f3)
  # the folders set right as root, with the group active (sg: a new member has it without logging in again)
  if id -G | tr ' ' '\n' | grep -qx "$gid" || ! command -v sg >/dev/null 2>&1; then
    EAX_SETUP_GROUPS_SHELL=1 EAX_HOST_GID="$gid" "$BASH" ./eaxpy.sh setup-groups
  else
    EAX_SETUP_GROUPS_SHELL=1 EAX_HOST_GID="$gid" sg "$g" -c "$(printf '%q ' "$BASH" ./eaxpy.sh setup-groups)"
  fi
}
if [ "$CMD" = setup-groups ]; then setup_groups; exit $?; fi
operators_group
operators_others() {   # the end of a start: who else may operate it, and how to add them
  [ "$(uname -s)" = Linux ] && getent group "$EAX_OPERATORS_GROUP" >/dev/null 2>&1 || return 0
  local who; who=$(getent group "$EAX_OPERATORS_GROUP" | cut -d: -f4)
  echo "Who may operate EA Explorer here (read and replace its backups, imports and exports): the group $EAX_OPERATORS_GROUP (${who:-nobody yet})."
  echo "  To add someone: sudo usermod -aG $EAX_OPERATORS_GROUP <their user>  (they log in again; then ./eax.sh up shares the folders with them)."
}

# ------------------------------------------------------------------ help
# The help is read from eaxcli/help.txt, the one source for every form of eax (D331; tests/test_eax_help.py):
# show_help prints the overview, one command in full (show_help stop) or everything (show_help --all).
show_help() {
  awk -v form=sh -v eax="./eax.sh" -v want="${1:-}" -v arg="${2:-}" '
    function rep(s,   i, o) { o = ""; while ((i = index(s, "{eax}")) > 0) { o = o substr(s, 1, i - 1) eax; s = substr(s, i + 5) } return o s }
    function out(s) { print rep(s) }
    function block(c,   n, nm, h, k) {
      n = split(cnames[c], nm, "|"); h = "  " nm[1]; if (cargs[c] != "") h = h " " cargs[c]
      if (n > 1) { h = h "   (also: " nm[2]; for (k = 3; k <= n; k++) h = h ", " nm[k]; h = h ")" }
      out(h); out("    " csum[c])
      for (k = 1; k <= cd[c]; k++) out("    " cdet[c, k])
      if (ce[c] > 0) { out("    Examples:"); for (k = 1; k <= ce[c]; k++) out("      " cex[c, k]) }
    }
    BEGIN { where = "intro"; ns = 0; nc = 0; ni = 0; nf = 0; nintro = 0; cur = 0 }
    {
      line = $0; sub(/[ \t\r]+$/, "", line)
      if (substr(line, 1, 1) == ";") next
      if (match(line, /^\[(win|unix|ps1|sh|py)\]/)) {
        tag = substr(line, 2, RLENGTH - 2)
        if (tag != form && tag != "unix") next
        line = substr(line, RLENGTH + 1); if (substr(line, 1, 1) == " ") line = substr(line, 2)
      }
      if (where == "footer") { foot[++nf] = line; next }
      if (line == "@footer") { where = "footer"; next }
      if (substr(line, 1, 10) == "@internal ") {
        r = substr(line, 11); p = index(r, " "); ni++; iname[ni] = substr(r, 1, p - 1); iwhat[ni] = substr(r, p + 1); next
      }
      if (substr(line, 1, 3) == "## ") { ns++; stitle[ns] = substr(line, 4); snotes[ns] = 0; where = "section"; cur = 0; next }
      if (substr(line, 1, 4) == "### ") {
        r = substr(line, 5); p = index(r, " ")
        nc++; if (p) { cnames[nc] = substr(r, 1, p - 1); cargs[nc] = substr(r, p + 1) } else { cnames[nc] = r; cargs[nc] = "" }
        csec[nc] = ns; cd[nc] = 0; ce[nc] = 0; csum[nc] = ""; cur = nc; next
      }
      if (where == "intro") { if (line != "") intro[++nintro] = line; next }
      if (substr(line, 1, 2) == ": " && cur == 0) { snotes[ns]++; snote[ns, snotes[ns]] = substr(line, 3); next }
      if (cur == 0) next
      if (substr(line, 1, 2) == "> ") { csum[cur] = substr(line, 3); next }
      if (substr(line, 1, 2) == "$ ") { ce[cur]++; cex[cur, ce[cur]] = substr(line, 3); next }
      if (line != "") { cd[cur]++; cdet[cur, cd[cur]] = line }
    }
    function text(c,   n, nm, k, t) {
      n = split(cnames[c], nm, "|"); t = nm[1]; for (k = 2; k <= n; k++) t = t " " nm[k]
      t = t " " cargs[c] " " csum[c]
      for (k = 1; k <= cd[c]; k++) t = t " " cdet[c, k]
      for (k = 1; k <= ce[c]; k++) t = t " " cex[c, k]
      return tolower(t)
    }
    END {
      while (nf > 0 && foot[nf] == "") nf--
      if (want == "--groups") { for (s = 1; s <= ns; s++) out(sprintf("%4d  %s", s, stitle[s])); exit 0 }
      if (want == "--group") {
        n = (arg ~ /^[0-9]+$/) ? arg + 0 : 0
        if (n < 1 || n > ns) { out("No group " arg "."); exit 1 }
        out(stitle[n]); for (k = 1; k <= snotes[n]; k++) out("  " snote[n, k])
        for (c = 1; c <= nc; c++) if (csec[c] == n) { out(""); block(c) }
        exit 0
      }
      if (want == "--search") {
        w = tolower(arg); found = 0
        for (c = 1; c <= nc; c++) if (w != "" && index(text(c), w) > 0) { if (found) out(""); block(c); found = 1 }
        if (!found) { out("Nothing found for '\''" arg "'\''."); exit 1 }
        exit 0
      }
      if (want == "" || want == "--all") {
        for (i = 1; i <= nintro; i++) out(intro[i])
        for (s = 1; s <= ns; s++) {
          out(""); out(stitle[s])
          for (k = 1; k <= snotes[s]; k++) out("  " snote[s, k])
          for (c = 1; c <= nc; c++) {
            if (csec[c] != s) continue
            if (want != "") { out(""); block(c); continue }
            lab = cnames[c]; gsub(/\|/, ", ", lab); if (cargs[c] != "") lab = lab " " cargs[c]
            if (length(lab) <= 20) out(sprintf("  %-22s%s", lab, csum[c]))
            else { out("  " lab); out(sprintf("%24s%s", "", csum[c])) }
          }
        }
        if (want != "" && ni > 0) {
          out(""); out("Internal (run by eax itself; not for typing)")
          for (i = 1; i <= ni; i++) out(sprintf("  %-22s%s", iname[i], iwhat[i]))
        }
        out(""); for (i = 1; i <= nf; i++) out(foot[i])
        exit 0
      }
      for (c = 1; c <= nc; c++) {
        n = split(cnames[c], nm, "|")
        for (k = 1; k <= n; k++) if (nm[k] == want) { block(c); exit 0 }
      }
      for (i = 1; i <= ni; i++) if (iname[i] == want) { out("  " iname[i]); out("    " iwhat[i]); exit 0 }
      out("No command '\''" want "'\''. Run {eax} help to list them."); exit 1
    }' eaxcli/help.txt
}

# eax document (D331): every command in full, from eaxcli/help.txt, as a web page (eaxcli/document.html with the help
# copied in; eaxpy and eax.ps1 make the same file) or in the console (a menu of the groups, page by page)
document_web() {
  mkdir -p work/docs
  local out=work/docs/eax-commands.html
  awk -v form=sh -v eax="./eax.sh" -v win=false -v helpfile=eaxcli/help.txt '
    function rep(s, k, v,   i, o) { o = ""; while ((i = index(s, k)) > 0) { o = o substr(s, 1, i - 1) v; s = substr(s, i + length(k)) } return o s }
    { sub(/\r$/, "") }
    $0 == "__HELP__" { while ((getline l < helpfile) > 0) { sub(/\r$/, "", l); print l } next }
    { print rep(rep(rep($0, "__FORM__", form), "__EAX__", eax), "__WINDOWS__", win) }' eaxcli/document.html > "$out"
  echo "The commands as a web page: $out"
  [ -n "${EAX_NO_BROWSER:-}" ] && return 0
  if [ "$(uname)" = Darwin ]; then open "$out"
  elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$out" >/dev/null 2>&1 || echo "Open it in your browser."
  else echo "Open it in your browser."; fi
}

page_out() {
  local n=0 rows k line
  rows=$(( $(tput lines 2>/dev/null || echo 24) - 2 )); [ "$rows" -lt 10 ] && rows=10
  while IFS= read -r line; do
    printf '%s\n' "$line"; n=$((n + 1))
    if [ "$n" -ge "$rows" ] && [ -t 1 ]; then      # pages only on a terminal (piped or tested: all of it)
      n=0; read -r -p "-- Enter for more, q to stop -- " k </dev/tty || break
      [ "$k" = q ] && break
    fi
  done
}

document_console() {
  local a w
  while true; do
    echo; echo "EA Explorer commands (./eax.sh document)"; show_help --groups
    read -r -p "Number, s to search, q to quit: " a || return 0
    case "$a" in
      q|Q) return 0 ;;
      s|S) read -r -p "Search for: " w || return 0; { show_help --search "$w" || true; } | page_out ;;
      "") ;;
      *[!0-9]*) echo "Choose a number, s or q." ;;
      *) { show_help --group "$a" || true; } | page_out ;;
    esac
  done
}

document() {
  local mode="" a
  for a in "$@"; do case "$a" in --console) mode=console ;; --web) mode=web ;; esac; done
  if [ -z "$mode" ]; then
    read -r -p "Show the commands (1) here in the console or (2) as a web page in your browser? [1/2] " a || a=1
    case "$a" in 2|w|web) mode=web ;; *) mode=console ;; esac
  fi
  if [ "$mode" = web ]; then document_web; else document_console; fi
}

# ------------------------------------------------------------------ logging
start_log() {
  mkdir -p "$LOG_DIR"
  find "$LOG_DIR" -name '*.log' -mtime +14 -delete 2>/dev/null || true   # keep two weeks
  LOG="$LOG_DIR/eax-$STAMP-$CMD.log"
  exec 3>&1 4>&2                          # keep the plain console for "debug"
  # everything from here on goes to the console and the log (the log without colour codes, R2.10)
  exec > >(tee >(awk '{ gsub(/\033\[[0-9;]*m/, ""); print; fflush() }' >> "$LOG")) 2>&1
  echo "=== eax $* $(date '+%Y-%m-%dT%H:%M:%S%z')   folder $(pwd)   $(uname -sr)"
  echo "Log: $LOG"
}

# Masks passwords, secrets and keys before config or container output reaches a log
mask() {
  sed -E -e 's/((PASSWORD|SECRET|_KEY|URLENC)[A-Z_]*[[:space:]]*[:=][[:space:]]*).*/\1****/' \
         -e 's#(redis://:)[^@]+@#\1****@#g' \
         -e 's/("PASSWORD"[[:space:]]*:[[:space:]]*")[^"]*"/\1****"/g'
}

# ------------------------------------------------------------------ settings and compose
# Value of a setting, without surrounding single or double quotes
# The test runner for this version (D1197): built from the code; in an installation made from the deploy repository
# (EAX_IMAGES_FROM=registry) there is nothing to build it from, so it is pulled with the release's images (the full test
# of 15 Dec 2026: the basic install's smoke test stopped at once, "the test runner image ... is not there")
test_runner() {
  if [ "$(setting EAX_IMAGES_FROM)" = registry ]; then
    "$BASH" ./eaxpy.sh images pull --with-tests --missing
  else
    compose --profile test build testrunner
  fi
}

setting() {
  local v
  v=$(grep -E "^$1=" "$ENV_FILE" 2>/dev/null | head -n1 | cut -d= -f2- | tr -d '\r') || true
  v="${v#\'}"; v="${v%\'}"; v="${v#\"}"; v="${v%\"}"
  echo "${v:-${2:-}}"
}
# the services' own config (R6-F1, D745): work/config.env, the config file without its passwords and keys (each value the
# server template holds as change-me), is what the containers read as their settings; the passwords and keys reach them
# as files of their own (Docker secrets: docker-compose.yml's secrets, from this command's --env-file), never as
# environment variables. Written before every compose command, so it never falls behind the config file.
service_env() {
  [ -f "$ENV_FILE" ] || return 0
  local keys
  keys="$(grep -oE '^[A-Z0-9_]+=change-me' deploy/templates/eaexplorer.server.env | cut -d= -f1 | tr '\n' ' ') EAX_SMTP_PASSWORD EAX_MCP_DEV_TOKEN EAX_REMOTE_SECRET_KEY EAX_REPLICATION_PASSWORD EAX_TEST_USER_PASSWORD EAX_ARCHIVE_DB_URL EAX_CHANGELOG_DB_URL EAX_FARM_DB_URL EAX_FILES_DB_URL EAX_LIBRARY_MODELS_DB_URL EAX_OPERATIONS_DB_URL EAX_PERSONAL_DB_URL EAX_PROJECTS_DB_URL EAX_TESTS_DB_URL"
  { echo "# Written by eax from eaexplorer.env without its passwords and keys (R6-F1). Do not edit; change eaexplorer.env."
    tr -d '\r' < "$ENV_FILE" | awk -v keys="$keys" 'BEGIN { n = split(keys, a, " "); for (i = 1; i <= n; i++) k[a[i]] = 1 }
      { split($0, p, "="); if ($0 ~ /^[A-Z0-9_]+=/ && (p[1] in k)) next; print }'
  } > work/config.env
}
# where the data lives (R5.4, D687): with one base folder (EAX_DATA_ROOT), each folder is made and checked and its value
# put in this shell's environment before containers are made (eaxpy folders env); docker compose takes them from there
folders_env() {
  [ -z "${EAX_FOLDERS_RESOLVED:-}" ] || return 0
  grep -qE '^EAX_DATA_ROOT=.+' "$ENV_FILE" 2>/dev/null || [ -n "${EAX_DATA_ROOT:-}" ] || return 0
  local lines line
  lines=$("$ROOT/eaxpy.sh" folders env) || return 1
  while IFS= read -r line; do
    case "$line" in EAX_[A-Z_]*=*) export "$line" ;; esac
  done <<EOF_FOLDERS
$lines
EOF_FOLDERS
  export EAX_FOLDERS_RESOLVED=1
}
kind() { setting EAX_DEPLOYMENT laptop; }
# the build shown with the release (R2.47): EAX_BUILD as CI sets it, else the count of commits, so it goes up by one
# with every commit (D882), one more when files differ from the last commit; "dev" outside git; the commit and its
# time, so the API container is made again only when they change
build_id() {
  if [ -n "${EAX_BUILD:-}" ]; then echo "$EAX_BUILD"; return; fi
  n=$(git rev-list --count HEAD 2>/dev/null) || { echo dev; return; }
  case "$n" in ''|*[!0-9]*) echo dev; return ;; esac
  if [ -n "$(git status --porcelain --untracked-files=no 2>/dev/null)" ]; then n=$((n + 1)); fi
  echo "$n"
}
release() { sed -n 's/^version *= *"\(.*\)"/\1/p' services/api/version.toml 2>/dev/null; }
compose() {
  [ -f "$ENV_FILE" ] || { echo "No $ENV_FILE yet: run ./eax.sh init first."; return 1; }
  EAX_BUILD=$(build_id); EAX_COMMIT=${EAX_COMMIT:-$(git rev-parse HEAD 2>/dev/null || true)}
  EAX_BUILT_AT=${EAX_BUILT_AT:-$(git log -1 --format=%cI 2>/dev/null || true)}
  export EAX_BUILD EAX_COMMIT EAX_BUILT_AT
  service_env || return 1
  case "${1:-}" in up|run|create) folders_env || return 1 ;; esac
  # plain progress and no colour codes, so the log reads cleanly
  # scale-out extra files (phase 36.3, D521): EAX_COMPOSE_EXTRA=standby,shared-storage... (deploy/compose/scale)
  set -- $(compose_extra) "$@"
  docker compose --ansi never --progress plain --env-file "$ENV_FILE" \
    -f docker-compose.yml -f "deploy/compose/docker-compose.$(kind).yml" "$@"
}
compose_extra() {
  for x in $(setting EAX_COMPOSE_EXTRA "" | tr ',' ' '); do
    f="deploy/compose/scale/docker-compose.$x.yml"
    [ -f "$f" ] || { echo "EAX_COMPOSE_EXTRA names $x, but there is no $f." >&2; return 1; }
    printf -- '-f %s ' "$f"
  done
  # certificate mode (R6-C1, D743): the services sign in to the database with EA Explorer's own certificates
  [ "$(setting EAX_AUTH_MODE password)" = "certificate" ] && printf -- '-f %s ' deploy/compose/auth/docker-compose.certificate.yml
  return 0
}

# Versions, containers, images, every container's recent log and the (masked) config, into the log only
diagnostics() {
  {
    echo; echo "==================== DIAGNOSTICS $(date '+%Y-%m-%dT%H:%M:%S%z') ===================="
    echo "> docker version"; docker version 2>&1 || true
    echo "> docker compose version"; docker compose version 2>&1 || true
    echo "> docker info"; docker info --format 'CPUs {{.NCPU}}  Memory {{.MemTotal}}  Storage {{.Driver}}  OS {{.OperatingSystem}}' 2>&1 || true
    echo "> docker system df"; docker system df 2>&1 || true
    if [ -f "$ENV_FILE" ]; then
      echo "> settings in $ENV_FILE (images, site, deployment)"
      grep -E '^EAX_(IMAGE_|DEPLOYMENT|HOSTNAME|HTTPS?_PORT|VERSION)|^COMPOSE_' "$ENV_FILE" || true
      echo "> compose ps -a"; compose ps -a 2>&1 || true
      echo "> compose images"; compose images 2>&1 || true
      for s in $(compose config --services 2>/dev/null); do
        echo "> compose logs $s"; compose logs --no-color --timestamps --tail 300 "$s" 2>&1 | mask || true
      done
      echo "> compose config (secrets masked)"; compose config 2>&1 | mask || true
    else
      echo "No $ENV_FILE: run ./eax.sh init first."
    fi
    echo "==================== END DIAGNOSTICS ===================="
  } >> "$LOG" 2>&1
  echo "Diagnostics saved in $LOG"
}

# Runs compose; on failure, adds diagnostics to the log and stops
# the file systems after the containers (owner, 8 Nov 2026): read by the operations helper, and this machine's disk here
show_filesystems() {
  echo
  if [ -n "$(compose ps --status running -q ops 2>/dev/null)" ]; then
    compose exec -T ops python3 /app/ops.py filesystems 2>/dev/null || true
  else
    echo "File systems: the operations helper is not running, so Docker's disk is not read (docker system df below)."
    docker system df 2>/dev/null | sed 's/^/  /' || true
  fi
  echo "  This machine's disk for the project folder:"
  df -h "$(dirname "$0")" 2>/dev/null | sed 's/^/    /' || true
}

run_compose() {
  if ! compose "$@"; then
    echo "docker compose failed. Collecting diagnostics..."
    diagnostics
    err "docker compose failed. Full log with diagnostics: $LOG"
    exit 1
  fi
}

# ------------------------------------------------------------------ optional services (D191)
SERVICE_NAMES="reports documents drawio mcp change_log backups library views antivirus"
service_setting() {
  case "$1" in reports) echo EAX_SERVICE_REPORTS ;; documents) echo EAX_SERVICE_DOCUMENTS ;; drawio) echo EAX_SERVICE_DRAWIO ;;
    mcp) echo EAX_SERVICE_MCP ;; change_log) echo EAX_SERVICE_CHANGE_LOG ;; backups) echo EAX_SERVICE_BACKUPS ;;
    library) echo EAX_SERVICE_LIBRARY ;; views) echo EAX_SERVICE_VIEWS ;; antivirus) echo EAX_SERVICE_ANTIVIRUS ;; *) return 1 ;; esac
}
# virus scanning: off on a laptop unless switched on, not part of Lite or the Lab at all (D1236, D1241)
service_used() { [ "$1" != antivirus ] || [ "$(kind | tr '[:upper:]' '[:lower:]')" != lite ]; }
unused_containers() {
  local n out=""
  for n in $SERVICE_NAMES; do service_used "$n" || out="$out $(service_containers "$n")"; done
  echo "$out"
}
# compose services in start order (mcp and change_log run inside the api container)
service_containers() {
  case "$1" in reports) echo "reports-init reports" ;; documents) echo "dms-broker dms" ;; drawio) echo drawio ;;
    mcp|change_log) echo api ;; backups) echo backup ;; library) echo library ;; views) echo views ;; antivirus) echo clamav ;; esac
}
service_on() {
  local d=on v
  service_used "$1" || return 1
  [ "$1" = mcp ] && d=$(setting EAX_MCP_ENABLED on)
  [ "$1" = antivirus ] && [ "$(kind | tr '[:upper:]' '[:lower:]')" = laptop ] && d=off
  v=$(setting "$(service_setting "$1")" "$d" | tr '[:upper:]' '[:lower:]')
  case "$v" in off|false|0|no|disabled) return 1 ;; *) return 0 ;; esac
}
# work/services.env: the switches only (no secrets), read by the api container
write_services_file() {
  local n
  { echo "# Written by EA Explorer from eaexplorer.env: the service switches only (D191). Do not edit; change eaexplorer.env."
    for n in $SERVICE_NAMES; do echo "$(service_setting "$n")=$(service_on "$n" && echo on || echo off)"; done
  } > "$WORK_DIR/services.env"
  chmod 644 "$WORK_DIR/services.env"
}
off_containers() {
  local n out=""
  for n in $SERVICE_NAMES; do
    service_on "$n" && continue
    service_used "$n" || continue
    [ "$(service_containers "$n")" = api ] && continue
    out="$out $(service_containers "$n")"
  done
  echo "$out"
}
# up (all services): everything but the switched-off services; those are created, not started, so the console can
# switch them on later
# how many API and job servers (copies of the api container) run (D249): 1 to 16, 1 when not set
api_servers() {
  local n; n=$(setting EAX_API_SERVERS 1)
  case "$n" in ''|*[!0-9]*) n=1 ;; esac
  [ "$n" -lt 1 ] && n=1; [ "$n" -gt 16 ] && n=16
  echo "$n"
}
# The start-up in two tiers (D255): the core first (database, set-up, proxy, screens, sign-in, the API with the database
# upgrade and the built-in models), so people can sign in in a minute or two; everything else after it, in the
# background (Reports, Documents, draw.io, backups, the operations helper), while the API loads the sample data and
# measures data quality. The screens show each part red, amber or green (down, starting, up).
CORE_SERVICES="db setup proxy web keycloak api"
tiers() {  # sets FIRST, LATER and OFF
  local s
  local unused; unused=$(unused_containers)
  OFF=$(off_containers); FIRST=""; LATER=""
  for s in $(compose config --services); do
    case " $OFF $unused " in *" $s "*) continue ;; esac
    case " $CORE_SERVICES " in *" $s "*) FIRST="$FIRST $s" ;; *) LATER="$LATER $s" ;; esac
  done
}
# waits until the API (every copy) and Keycloak say healthy; shows each change
# what a core service still starting after a minute, or one that stopped, is stuck on: a known cause in its log, said
# once, with the commands that put it right (owner, 24 Dec 2026: "it should tell us with a log and also print out
# commands"; eaxcli/stuck.py). STUCK_SAID holds what was said already.
STUCK_SAID=""
show_stuck() {
  local out line skip=0
  out=$(EAX_TYPED=./eax.sh "$BASH" ./eaxpy.sh stuck api keycloak 2>/dev/null || true)
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    case "$line" in
      *" is stuck: "*) case "$STUCK_SAID" in *"|$line|"*) skip=1 ;; *) skip=0; STUCK_SAID="$STUCK_SAID|$line|" ;; esac ;;
    esac
    [ "$skip" = 1 ] || echo "$line"
  done <<< "$out"
}
wait_core() {
  local until=$(( $(date +%s) + 900 )) last="" rows now t0 looked=0
  t0=$(date +%s)
  while [ "$(date +%s)" -lt "$until" ]; do
    rows=$(compose ps -a --format '{{.Name}}|{{.State}}|{{.Health}}' api keycloak 2>/dev/null | grep '|' || true)
    now=$(echo "$rows" | awk -F'|' 'NF { printf "%s%s: %s", (n++ ? ", " : ""), $1, ($3 != "" ? $3 : $2) }')
    if [ -n "$now" ] && [ "$now" != "$last" ]; then echo "  $now"; last=$now; fi
    if [ "$(echo "$rows" | grep -c '|')" -ge 2 ] && ! echo "$rows" | awk -F'|' '$3 != "healthy"' | grep -q .; then return 0; fi
    if echo "$rows" | awk -F'|' '$2 == "exited" || $2 == "dead"' | grep -q .; then
      echo "A core container stopped; see ./eax.sh logs api (or keycloak)."; show_stuck; return 1
    fi
    if [ $(( $(date +%s) - t0 )) -ge 60 ] && [ $(( $(date +%s) - looked )) -ge 30 ]; then looked=$(date +%s); show_stuck; fi
    sleep 5
  done
  echo "The API or sign-in was not ready after 15 minutes; see ./eax.sh logs api (or keycloak)."
  show_stuck
  return 1
}
# --wait-all: waits until every part is up (the API's start-up status, D255): Reports, Documents, Diagrams, the sample data
wait_all() {
  local mins=${1:-30} until t0 last="" now
  # mins 0: no limit, until everything has loaded or a part is down (the full test, D1097)
  if [ "$mins" -le 0 ]; then until=$(( $(date +%s) + 10 * 365 * 86400 )); else until=$(( $(date +%s) + mins * 60 )); fi; t0=$(date +%s)
  echo "Waiting for everything to load: Reports, Documents (its pages read too), Diagrams, the packs and the sample data..."
  while [ "$(date +%s)" -lt "$until" ]; do
    now=$(compose exec -T api python -c "import json,urllib.request as u; d=json.load(u.urlopen('http://localhost:8000/api/startup',timeout=20)); s=d['overall']; s='starting' if s=='up' and d.get('loaded') is False else s; print(s+'|'+', '.join(p['key']+': '+p['status'] for p in d['parts']))" 2>/dev/null | tail -n1 || true)
    if [ -n "$now" ] && [ "$now" != "$last" ]; then echo "  ${now#*|}"; last=$now; fi
    case "$now" in
      up\|*) echo "Everything is up after $(( $(date +%s) - t0 )) s."; return 0 ;;
      down\|*) if ! echo "$now" | grep -q starting; then echo "Started, but not everything is up (see above): ./eax.sh logs <service>."; return 0; fi ;;
    esac
    sleep 10
  done
  echo "Not everything was up after $mins minutes (see above); EA Explorer is usable, the rest may still come."
}
# Containers that are not part of running EA Explorer (owner, 19 Nov 2026, 05:45): SonarQube and its scanner, k6, the
# platform's always-on test runner and a test run that has finished; up and down remove them (a running test is never
# stopped). Kept in step with eax.ps1's Remove-Extras and eaxcli/stack.py's remove_extras (D331).
EXTRA_CONTAINERS="sonarqube sonar-scanner k6 testrunner-service"
remove_extras() {
  local names="$EXTRA_CONTAINERS"
  [ -z "$(compose --profile test ps --status running -q testrunner 2>/dev/null)" ] && names="$names testrunner"
  # shellcheck disable=SC2086
  compose --profile test --profile platform rm -s -f $names >/dev/null 2>&1 || true
  # a test's own containers (scanners, k6) its run left behind; a run still going (its heartbeat fresh) keeps them
  docker ps -a --filter label=eaexplorer.test --format '{{.Names}} {{.Label "eaexplorer.test"}}' 2>/dev/null |
  while read -r name folder; do
    [ -n "$name" ] || continue
    beat="$WORK_DIR/tests/$folder/.alive"
    case "$folder" in ''|*/*|*..*) beat="" ;; esac
    if [ -n "$beat" ] && [ -n "$(find "$beat" -mmin -3 2>/dev/null)" ]; then continue; fi
    docker rm -f "$name" >/dev/null 2>&1 || true
  done
}
# start-later: the second tier, the rest without touching the core, then the switched-off ones created
start_later() {
  tiers
  if [ -n "${LATER// }" ]; then
    echo "Starting after the core (D255):$LATER"
    # shellcheck disable=SC2086
    compose up -d --build --no-deps $LATER || true
  fi
  if [ -n "${OFF// }" ]; then
    # shellcheck disable=SC2086
    compose create --build $OFF || true
    # shellcheck disable=SC2086
    compose stop $OFF >/dev/null 2>&1 || true
  fi
  remove_extras      # nothing that is not part of running EA Explorer (test, scan and platform containers)
  echo "Everything is started."
}
up_services() {
  local t0
  write_services_file
  if [ "$#" -gt 0 ]; then
    case " $* " in *" api "*) compose up -d --build --scale "api=$(api_servers)" "$@" ;; *) compose up -d --build "$@" ;; esac
    return
  fi
  if [ "$(setting EAX_IMAGES_FROM)" = registry ]; then   # made from the deploy repository: our images pulled (D973)
    "$BASH" ./eaxpy.sh images pull $([ "${EAX_BUILD_PULL:-}" = 1 ] || echo --missing) || return 1
  elif [ "${EAX_BUILD_PULL:-}" = 1 ]; then   # a clean rebuild: fresh base images, with their fixes (R3.12, D673)
    echo "Fetching the current base images and building on them (a clean rebuild)..."
    if [ -n "$(unused_containers | tr -d ' ')" ]; then   # not ClamAV's image in Lite or the Lab (D1241)
      local unused wanted="" s; unused=$(unused_containers)
      for s in $(compose config --services); do case " $unused " in *" $s "*) ;; *) wanted="$wanted $s" ;; esac; done
      # shellcheck disable=SC2086
      compose pull --ignore-buildable --quiet $wanted || true
    else
      compose pull --ignore-buildable --quiet || true
    fi
    # --no-cache too (D951): an unchanged base image kept the Debian fixes' layer built before, without newer fixes
    compose build --pull --no-cache || return 1
  fi
  tiers
  [ -n "${OFF// }" ] && echo "Switched off (D191):$OFF: created, not started."
  echo "Starting the core first (D255):$FIRST"
  # shellcheck disable=SC2086
  compose up -d --build --scale "api=$(api_servers)" $FIRST || return 1
  echo "Waiting for the API and sign-in to be ready (the database upgrade and the built-in models come first)..."
  t0=$(date +%s)
  if wait_core; then READY=$(( $(date +%s) - t0 )); else READY=""; fi
  if [ -n "$WAIT_ALL" ]; then        # --wait-all: the rest now, in this terminal, and wait until everything is up
    start_later
    wait_all
    return 0
  fi
  # the second tier in the background, with its own log, so this terminal is free at once
  nohup "$BASH" "$0" start-later >/dev/null 2>&1 &
  echo "Reports, documents, draw.io, backups and the operations helper start now in the background (log: work/logs/eax-*-start-later.log)."
  echo "(To wait for everything instead: ./eax.sh up --wait-all.)"
  if [ -n "$READY" ]; then
    echo "EA Explorer is ready after ${READY} s: you can sign in."
    echo "Still starting in the background: Reports, Documents, Diagrams and the sample data; the screens show each in red, amber or green (down, starting, up)."
    if [ ! -f "$WORK_DIR/.check-hint-shown" ]; then   # the first start: how to check it (D582)
      echo "Check your installation: System admin > Self-test > Smoke test > Start (it prepares what it needs);"
      echo "  or ./eax.sh test (smoke) or ./eax.sh test full."
      echo "  Results: Self-test > History and the report. Steps: docs/deployment.md, \"Check your installation\"."
      : > "$WORK_DIR/.check-hint-shown" 2>/dev/null || true
    fi
  fi
}
show_services() {
  local n
  for n in $SERVICE_NAMES; do
    printf '%-11s %-4s %s=%s   containers: %s\n' "$n" "$(service_on "$n" && echo on || echo off)" "$(service_setting "$n")" \
      "$(setting "$(service_setting "$n")" on)" "$(service_containers "$n")"
  done
  run_compose ps -a
}
set_service() {
  local n="${1:-}" v="${2:-}" key copy
  key=$(service_setting "$n") || { err "unknown service '$n'. One of: $SERVICE_NAMES"; exit 1; }
  case "$v" in on|off) ;; *) err "say on or off: ./eax.sh service $n on"; exit 1 ;; esac
  service_used "$n" || { err "this kind of installation ($(kind)) has no $n (D1236): your own computer's antivirus checks files here"; exit 1; }
  mkdir -p "$WORK_DIR/config-history"
  copy="eaexplorer.env.$(date -u +%Y%m%d-%H%M%S).$(echo "${USER:-eax}" | tr -c 'A-Za-z0-9_.\n-' '-').$n-$v"
  cp -p "$ENV_FILE" "$WORK_DIR/config-history/$copy"
  if grep -qE "^[[:space:]]*$key[[:space:]]*=" "$ENV_FILE"; then
    sed -i.bak -E "s|^[[:space:]]*$key[[:space:]]*=.*|$key=$v|" "$ENV_FILE" && rm -f "$ENV_FILE.bak"
  else
    printf '\n%s=%s\n' "$key" "$v" >> "$ENV_FILE"
  fi
  [ "$n" = mcp ] && { sed -i.bak -E '/^[[:space:]]*EAX_MCP_ENABLED[[:space:]]*=/d' "$ENV_FILE" && rm -f "$ENV_FILE.bak"; }
  write_services_file
  echo "$key=$v written (the config file before is kept as $WORK_DIR/config-history/$copy)."
  # shellcheck disable=SC2046
  if [ "$(service_containers "$n")" = api ]; then run_compose restart api
  elif [ "$v" = on ]; then run_compose up -d $(service_containers "$n")
  else run_compose stop $(service_containers "$n"); fi
}

# ------------------------------------------------------------------ output helpers
show_urls() {
  local H P S
  H=$(setting EAX_HOSTNAME localhost); P=$(setting EAX_HTTPS_PORT 443)
  S=$([ "$P" = "443" ] && echo "" || echo ":$P")
  echo "Start page:  https://$H$S/"
  echo "Swagger:     https://$H$S/api/docs"
  if service_on reports; then echo "Reports:     https://reports.$H$S/"; fi
  if service_on documents; then echo "Documents:   https://docs.$H$S/"; fi
  echo "Keycloak:    https://$H$S/auth/admin/"
  if service_on mcp; then echo "MCP server:  https://$H$S/mcp"; fi
  if [ "$(setting EAX_HTTP_API_MCP false)" = "true" ]; then
    local HP; HP=$(setting EAX_HTTP_PORT 80); [ "$HP" = "80" ] && HP="" || HP=":$HP"
    echo "Also on plain http (this computer only): http://localhost$HP/api/docs and http://localhost$HP/mcp"
  fi
  show_templates_hint
  return 0
}
# one-time admin task (phase 13, D262): the TOGAF template deliverables are bought or downloaded from The Open Group
# (publication I094) and kept in the library folder, never in git; shown until the folder has them
show_templates_hint() {
  local dir togaf
  dir=$(setting EAX_LIBRARY_DIR ./library); togaf="$dir/templates/togaf"
  if [ -d "$togaf" ] && find "$togaf" -type f \( -name '*.docx' -o -name '*.doc' -o -name '*.pptx' -o -name '*.xlsx' \) | grep -q .; then
    return 0
  fi
  echo
  echo "One-time admin task: the TOGAF template deliverables (for architecture projects)"
  echo "  1. Download 'The TOGAF Standard, 10th Edition - Template Deliverables' (The Open Group publication I094):"
  echo "     https://publications.opengroup.org/i094"
  echo "  2. Unzip it into $togaf, keeping its phase folders (the files stay on this computer; git ignores them)."
  echo "     To use another folder, set EAX_LIBRARY_DIR in $ENV_FILE (it must hold templates/togaf) and run ./eax.sh up."
  echo "  3. As a Super Admin: Administration > Project library > Load templates from the folder."
}

# ------------------------------------------------------------------ the local certificate (D107)
ca_path() {
  local d; d=$(setting EAX_TLS_DIR ./work/data/tls)
  case "$d" in */*) echo "$d/ca.crt" ;; *) echo "" ;; esac
}
trust() {
  local ca; ca=$(ca_path)
  [ -n "$ca" ] || { err "EAX_TLS_DIR is a Docker volume; copy ca.crt out with: docker compose cp setup:/tls/ca.crt ."; exit 1; }
  if [ "${1:-}" = "--remove" ]; then
    if [ "$(uname)" = Darwin ]; then
      while security delete-certificate -c "EA Explorer local CA" ~/Library/Keychains/login.keychain-db >/dev/null 2>&1; do :; done
      echo "Removed EA Explorer certificates from your login keychain."
    else
      echo "Run: sudo rm -f /usr/local/share/ca-certificates/eaexplorer-local-ca.crt && sudo update-ca-certificates --fresh"
    fi
    return 0
  fi
  [ -f "$ca" ] || { err "no $ca yet: run ./eax.sh up first (the setup service makes it)."; exit 1; }
  if [ "$(uname)" = Darwin ]; then
    while security delete-certificate -c "EA Explorer local CA" ~/Library/Keychains/login.keychain-db >/dev/null 2>&1; do :; done
    security add-trusted-cert -r trustRoot -k ~/Library/Keychains/login.keychain-db "$ca"
    echo "Trusted (macOS asks for your password). Restart the browser."
  else
    echo "Run: sudo cp $ca /usr/local/share/ca-certificates/eaexplorer-local-ca.crt && sudo update-ca-certificates"
    echo "Chrome and Firefox on Linux keep their own lists: import $ca there (Settings > Certificates > Authorities)."
  fi
  echo "MCP clients that run on Node (Claude Code, mcp-remote): export NODE_EXTRA_CA_CERTS=\"$(pwd)/$ca\""
}

# the logins go to the screen only (fd 3), never to this command's log (D975)
show_logins() {
  show_logins_on_screen >&3
  echo "(the logins were shown on the screen; they are not written to this log)"
}
show_logins_on_screen() {
  if [ "$(kind)" != "laptop" ]; then
    echo "Logins are only printed for a laptop (development) installation. See $ENV_FILE."
    return 0
  fi
  echo
  echo "================ DEVELOPMENT LOGINS (laptop only - never use these on a server) ================"
  printf '%-34s %-14s %-16s %s\n' "Account" "User" "Password" "Notes"
  printf '%-34s %-14s %-16s %s\n' "EA Explorer (Keycloak realm)" "$(setting EAX_FIRST_ADMIN_USER eaadmin)" "$(setting EAX_FIRST_ADMIN_PASSWORD)" "start page sign-in; Superset and Mayan via SSO"
  printf '%-34s %-14s %-16s %s\n' "Keycloak administrator" "$(setting EAX_KC_ADMIN kcadmin)" "$(setting EAX_KC_ADMIN_PASSWORD)" "/auth/admin/ (master realm)"
  printf '%-34s %-14s %-16s %s\n' "Superset break-glass admin" "admin" "$(setting EAX_SUPERSET_ADMIN_PASSWORD)" "only when EAX_SUPERSET_AUTH=db"
  printf '%-34s %-14s %-16s %s\n' "Mayan EDMS administrator" "$(setting EAX_MAYAN_ADMIN_USER admin)" "$(setting EAX_MAYAN_ADMIN_PASSWORD)" "local Mayan account"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL superuser" "postgres" "$(setting EAX_DB_SUPERUSER_PASSWORD)" "docker compose exec db psql -U postgres"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL EA Explorer" "eax_app" "$(setting EAX_DB_PASSWORD)" "database $(setting EAX_DB_NAME eaexplorer)"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL reporting (read only)" "eax_report" "$(setting EAX_DB_REPORT_PASSWORD)" "schema rpt"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL installer" "eax_migrator" "$(setting EAX_DB_MIGRATOR_PASSWORD)" "loads reference models only"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL Keycloak" "keycloak" "$(setting EAX_KEYCLOAK_DB_PASSWORD)" "database keycloak"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL Superset" "superset" "$(setting EAX_SUPERSET_DB_PASSWORD)" "database superset"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL Mayan" "mayan" "$(setting EAX_MAYAN_DB_PASSWORD)" "database mayan"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL Library" "eax_library" "$(setting EAX_LIBRARY_DB_PASSWORD)" "database eaxlibrary"
  printf '%-34s %-14s %-16s %s\n' "PostgreSQL Views" "eax_views" "$(setting EAX_VIEWS_DB_PASSWORD)" "database eaxviews"
  printf '%-34s %-14s %-16s %s\n' "Mayan broker (Valkey)" "(none)" "$(setting EAX_DMS_BROKER_PASSWORD)" "password only"
  printf '%-34s %-14s %-16s %s\n' "MCP server (development token)" "(bearer)" "$(setting EAX_MCP_DEV_TOKEN)" "https://localhost/mcp or http://localhost/mcp"
  printf '%-34s %-14s %-16s %s\n' "Keycloak client secrets" "superset/mayan" "$(setting EAX_SUPERSET_OIDC_SECRET)" "OIDC clients"
  printf '%-34s %-14s %-16s %s\n' "Keycloak API client (eax-admin)" "eax-admin" "$(setting EAX_KC_SERVICE_SECRET)" "reads people and roles"
  printf '%-34s %-14s %-16s %s\n' "Break-glass account" "break-glass" "$(setting EAX_BREAK_GLASS_PASSWORD)" "when Keycloak is down: start page"
  local tpw; tpw="$(setting EAX_TEST_USER_PASSWORD)"; [ -n "$tpw" ] || tpw="$(setting EAX_FIRST_ADMIN_PASSWORD)"
  echo "Test users (phase 3.1): global role in Keycloak; model roles given per model in EA Explorer:"
  for row in "user_super_admin|eax-super-admin|everything, every model" \
             "user_it_admin|eax-it-admin|runs the installation; no models" \
             "user_keycloak_admin|eax-keycloak-admin|Keycloak console of the realm" \
             "user_user_admin|eax-user-admin|Users page, role mapping; reads no model" \
             "user_library_admin|eax-library-admin|curates the model library: create, publish, promote, upload, withdraw" \
             "user_model_creator|eax-model-creator|creates models; Model Admin: Karoo Re, Lean EA metamodel, Karoo Digital" \
             "user_model_admin|eax-user|Model Admin: Fynbos group, Fynbos Life, Protea demo; Architect: Sample" \
             "user_architect|eax-user|Architect: Sample, Fynbos Life, Protea demo; Model Sub Admin + Report Viewer: Fynbos Commercial" \
             "user_model_sub_admin|eax-user|Model Sub Admin: Sample, Fynbos Life, Fynbos Commercial, Karoo Re" \
             "user_committer|eax-user|Committer: Protea demo, Sample (commits what others ask to commit)" \
             "user_history_viewer|eax-user|History Viewer and Report Viewer: Protea demo (sees everyone's commits)" \
             "user_report_viewer|eax-user|Report Viewer: Fynbos group, Sample, Protea demo" \
             "user_global_architect|eax-user|Architect on every model" \
             "user_project_admin|eax-user|Project Admin of the sample architecture project (runs its setup and people)" \
             "user_lead_architect|eax-user|Lead Architect of the sample architecture project" \
             "user_stakeholder|eax-user|Stakeholder of the sample architecture project (reads; approves documents in 13.1)" \
             "user_project_manager|eax-user|Project Manager of the sample and demo projects (plan, tasks, people, sign-off; no model content)"; do
    IFS='|' read -r u r n <<< "$row"
    printf '  %-32s %-22s %-16s %s\n' "$r" "$u" "$tpw" "$n"
  done
  echo "================================================================================================="
}

# Follows every container's log into work/logs/containers-<stamp>.log (and the console) until Ctrl+C
show_part_urls() {
  echo
  echo "Started: $* (and what they depend on). The rest stays stopped."
  case " $* " in *" api "*)
    echo "The API goes through nginx: start it too with  ./eax.sh up api proxy  (no Keycloak needed for public endpoints):"
    echo "  Swagger:    https://localhost/api/docs   (laptop also http://localhost/api/docs)"
    echo "  Heartbeat:  https://localhost/api/v1/heartbeat" ;;
  esac
  echo "Stop everything with ./eax.sh down"
}

watch_containers() {
  local f="$LOG_DIR/containers-$STAMP.log"
  echo
  echo "Recording every container's log to $f"
  echo "Leave this window open while you test; press Ctrl+C to stop recording (the containers keep running)."
  compose logs -f --no-color --timestamps --tail 500 "$@" 2>&1 | mask | tee -a "$f" >&3 || true
}

# Stops the containers and empties the work folder (no log: the logs folder is being deleted)
cleanup() {
  local all=false yes=false cert=false a
  for a in "$@"; do
    case "$a" in --all) all=true ;; --yes|-y) yes=true ;; --certificate) cert=true ;; *) err "unknown option $a"; exit 1 ;; esac
  done
  echo "This deletes everything in $(pwd)/$WORK_DIR: the config file, all logs, the laptop data folders, and every backup and"
  echo "restore log (work/backups)."
  $all && echo "With --all it also deletes the Docker volumes: the databases and documents start empty."
  if ! $yes; then
    read -r -p "Type yes to continue: " answer
    [ "$answer" = "yes" ] || { echo "Nothing deleted."; exit 0; }
  fi
  # the logs first, where no reset deletes them (R2.30); a log backup never stops the cleanup
  # the Jenkins agent stopped first: it holds its log open in work/logs (owner's clean-restart, 18 Nov 2026, 09:49)
  [ -f "$WORK_DIR/jenkins/agent.pid" ] && { "$BASH" ./eaxpy.sh jenkins stop-agent || true; }
  # and any agent of this installation still running without its pid file (a cleanup stopped half way)
  command -v pkill >/dev/null 2>&1 && pkill -f "$(pwd)/eaxpy.py jenkins agent" 2>/dev/null || true
  "$BASH" ./eaxpy.sh logs backup before-cleanup --outside-work --then-clear || echo "The logs could not be backed up first."
  if [ -f "$ENV_FILE" ]; then
    if $all; then compose down -v --remove-orphans || true; else compose down --remove-orphans || true; fi
  elif $all; then
    echo "No $ENV_FILE, so the Docker volumes cannot be found by name; remove them with: docker volume ls"
  fi
  if $cert; then
    # work/tools (uv and its Python, for eaxpy.sh, D331) is kept either way
    find "${WORK_DIR:?}" -mindepth 1 -maxdepth 1 ! -name tools -exec rm -rf {} + 2>/dev/null || true
    echo "The work folder is empty. Run ./eax.sh init laptop to start again."
  else
    # keep work/data/tls: the local certificate you trusted with ./eax.sh trust (D107)
    find "${WORK_DIR:?}" -mindepth 1 -maxdepth 1 ! -name data ! -name tools -exec rm -rf {} + 2>/dev/null || true
    [ -d "$WORK_DIR/data" ] && find "$WORK_DIR/data" -mindepth 1 -maxdepth 1 ! -name tls -exec rm -rf {} + 2>/dev/null || true
  fi
  # backups and restore logs are written by the containers (as root on Linux): if any are left, a container removes them
  if [ -d "$WORK_DIR/backups" ] || [ -d "$WORK_DIR/data/backups" ]; then
    docker run --rm -v "$(pwd)/$WORK_DIR:/w" --entrypoint sh "${EAX_IMAGE_POSTGRES:-postgres:17-alpine}" -c 'rm -rf /w/backups /w/data/backups' \
      >/dev/null 2>&1 || true
  fi
  if [ -d "$WORK_DIR/backups" ]; then
    warn "WARNING: $WORK_DIR/backups could not be deleted completely: delete it by hand (sudo rm -rf $WORK_DIR/backups)."
  else
    echo "Every backup and restore log is deleted."
  fi
  if $cert; then :
  else
    echo "The work folder is empty apart from the local certificate (work/data/tls). Run ./eax.sh init laptop to start again."
  fi
}

# Backups and restores from the command line (D227) need the database, the backup container and the operations helper
backup_helpers() { compose up -d db backup ops >/dev/null; }

# Stops early with a plain message when the Docker engine is not reachable
assert_docker() {
  if ! docker info --format '{{.ServerVersion}}' >/dev/null 2>&1; then
    err "Docker is not running (or still starting). Start Docker Desktop or the Docker service, check with: docker version (it must show a Server section), then run this again."
    exit 1
  fi
}

# the console (phase 13.5, D330): a numbered menu for getting a system that is down back up. It runs in the operations
# helper (services/ops/console.py); what needs this machine (start, stop, diagnostics, any eax command) it hands back
# here by its exit code. No sign-in: being on the machine is the trust. With --server: another installation, its API.
console() {
  local self="./$(basename "${BASH_SOURCE[0]}")" code stopped="" line ver
  if [[ " $* " == *" --server "* ]]; then
    assert_docker; compose run --rm --no-deps api python -m eax.console_cli remote "$@"; return
  fi
  ver=$(sed -n 's/^version = "\(.*\)"/\1/p' services/api/version.toml)
  while true; do
    code=99
    if docker info --format '{{.ServerVersion}}' >/dev/null 2>&1 && [ -f "$ENV_FILE" ] && [ -z "$stopped" ]; then
      # built first: an ops image from before the console has no console.py (a rebuild takes seconds when nothing changed)
      echo "Starting the console (the operations helper; the first time it is built, a minute)..."
      if compose up -d --build --no-deps ops >/dev/null 2>&1; then
        set +e; compose exec ops python3 /app/console.py --version "$ver"; code=$?; set -e
        case "$code" in 0|20|21|23|25|26|27|28|29) ;; *)   # it failed: the basic menu, not the same failure again
          echo "The console stopped with an error (exit $code); the basic menu follows. Its log: work/logs/console-*.log"; code=99 ;; esac
      fi
    fi
    if [ "$code" = 99 ]; then      # the helper could not start: only what this machine can do
      echo
      if [ -n "$stopped" ]; then echo "EA Explorer console (basic: everything is stopped)"
      else echo "EA Explorer console (basic: the operations helper is not running)"; fi
      docker info >/dev/null 2>&1 || echo "Docker is not running: start it, then choose 1."
      [ -f "$ENV_FILE" ] || echo "Not set up yet: there is no $ENV_FILE. Run ./eax.sh init laptop first."
      echo "  1  Start everything"; echo "  2  Save a diagnostics file for support"
      echo "  c  Command prompt (every eax command)"; echo "  q  Quit"
      read -r -p "Choose: " line || line=q
      case "$line" in 1) code=20 ;; 2) code=23 ;; c) code=25 ;; q) code=0 ;; *) code=98 ;; esac
    fi
    case "$code" in
      0) return ;;
      20) stopped=""; "$BASH" "$self" up || true ;;
      21) "$BASH" "$self" down || true; stopped=1 ;;
      23) "$BASH" "$self" diag || true ;;
      26) "$BASH" "$self" test || true ;;                 # the tests chosen in the console (D953)
      27) "$BASH" "$self" test full || true ;;
      28) "$BASH" "$self" test full --risky || true ;;
      29) "$BASH" "$self" test failed || true ;;
      25) echo "Type an eax command (for example: test, test full, test full --risky, test failed, logs api, services, backups). Empty or back: the menu."
          while read -r -p "eax> " line; do
            case "$line" in ""|back|b|menu) break ;; console*) echo "You are in the console already."; continue ;; esac
            # shellcheck disable=SC2086
            "$BASH" "$self" $line || true
          done ;;
    esac
  done
}

# did you mean (R2.29): the same rule as eaxcli/help.py suggest() and unknown()
unknown_command() {
  LC_ALL=C awk -v orig="$1" -v word="$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')" '
    function dist(a, b,   i, j, la, lb, p, c, x, y, z) {
      la = length(a); lb = length(b)
      for (j = 0; j <= lb; j++) p[j] = j
      for (i = 1; i <= la; i++) {
        c[0] = i
        for (j = 1; j <= lb; j++) {
          x = p[j] + 1; y = c[j - 1] + 1; z = p[j - 1] + (substr(a, i, 1) != substr(b, j, 1))
          c[j] = (x < y ? (x < z ? x : z) : (y < z ? y : z))
        }
        for (j = 0; j <= lb; j++) p[j] = c[j]
      }
      return p[lb]
    }
    { sub(/\r$/, "") }   # help.txt with Windows line ends (a checkout on Windows): no CR in a command name
    /^### / { split(substr($2, 1), nm, "|"); for (k in nm) seen[nm[k]] = 1 }
    END {
      most = (length(word) <= 3) ? 1 : 2; n = 0
      for (name in seen) {
        s = (length(word) >= 2 && index(name, word) == 1) ? 0 : dist(word, name)
        if (s <= most) { n++; key[n] = sprintf("%d %s", s, name) }
      }
      for (i = 2; i <= n; i++) { v = key[i]; for (j = i - 1; j >= 1 && key[j] > v; j--) key[j + 1] = key[j]; key[j + 1] = v }
      out = ""; for (i = 1; i <= n && i <= 3; i++) { sub(/^[0-9]+ /, "", key[i]); out = out (i > 1 ? ", " : "") key[i] }
      hint = (out != "") ? " Did you mean: " out "?" : ""
      printf "unknown command '\''%s'\''.%s Run ./eax.sh help, or ./eax.sh menu to pick one.", orig, hint
    }' eaxcli/help.txt
}

# ------------------------------------------------------------------ commands
# eax test --reset-survival: settings outlive a real reset (D561); eax test backup-restore, restore and full: the backup
# and restore test runs one command after another from eax itself (R5.6-B1): one Python program for every form
if [ "$CMD" = "test" ]; then case " $* " in *" test backup-cases "*|*" test release "*|*" test upgrade "*|*" test release-pack "*|*" test lifecycle "*|*" test status "*|*" --reset-survival "*|*" backup-restore "*|*" restore "*|*" full "*|*" sonar "*|*" test jenkins "*|*" test commands "*|*" test site-mirror "*|*" test ocr "*|*" --url "*) exec "$BASH" ./eaxpy.sh "$@" ;; esac; fi
[ "$CMD" = upgrade ] && exec "$BASH" ./eaxpy.sh "$@"   # one release up, the safe way (Release 22, D982)
[ "$CMD" = stuck ] && exec "$BASH" ./eaxpy.sh "$@"   # what a core service is stuck on (D1271): run by up while it waits
[ "$CMD" = release-pack ] && exec "$BASH" ./eaxpy.sh "$@"   # a release whole in one folder, for no internet (D1196)
[ "$CMD" = update-here ] && exec "$BASH" ./eaxpy.sh "$@"    # the updater on this computer (Windows; D1197)
[ "$CMD" = sync-sim ] && exec "$BASH" ./eaxpy.sh "$@"   # the site mirror simulator (owner, 29 Nov 2026)
[ "$CMD" = sync-demo ] && exec "$BASH" ./eaxpy.sh "$@"   # site pairing shown live (owner, 29 Nov 2026, 17:15)
case "$CMD" in
  help|-h|--help|/\?) show_help "${2:-}" "${3:-}"; exit $? ;;
  document)       shift; document "$@"; exit 0 ;;
  logs) case "${2:-}" in backup|clean) exec "$BASH" ./eaxpy.sh "$@" ;; esac ;;   # back up and clean the logs (R2.30)
esac
case "$CMD" in
  menu) EAX_FORM=sh exec "$BASH" ./eaxpy.sh menu ;;   # the numbered menu (R2.29), one Python program for every form
  screen) EAX_FORM=sh exec "$BASH" ./eaxpy.sh screen ;;   # the full screen (R3.1), Python with Textual
  measure) EAX_FORM=sh exec "$BASH" ./eaxpy.sh "$@" ;;   # memory measured in one go (R3.5-M1); eax commands run back here
  certs|deploy|secrets|packs|schedule|persist|folders|allow|drill|dr-pack|sign|verify|db|ticket|jobs|optimise|estimate|dev|permissions|jenkins|publish-results|setup|setup-groups|access|kill|hostname|settings|site|errors|sonar|images|diag)   # diag: the one Python report (R14.23); images (R9.12); packs (D546); schedule (D559); persist (R2.26); folders (R5.4); allow (R5.2); drill (R5.6-B2)
    # phase 36 (D498, D504): one Python program for every form (D500): eaxpy.sh fetches uv and Python into work/tools
    EAX_TYPED=./eax.sh exec "$BASH" ./eaxpy.sh "$@" ;;   # messages then say ./eax.sh, as typed (R14)
  restart)
    # down, then up: each as its own run of this script (own log); the data is kept
    for step in "down" "up${WAIT_ALL:+ --wait-all}"; do
      echo; echo "=== ./eax.sh $step"
      # shellcheck disable=SC2086
      "$BASH" "./$(basename "${BASH_SOURCE[0]}")" $step || { err "./eax.sh $step failed; restart stopped there."; exit 1; }
      # after down nothing runs: a maintenance page or a paused background left behind is stale (owner, 18 Nov 2026, 11:50)
      if [ "$step" = "down" ]; then
        for f in work/proxy/maintenance work/quiet.json; do
          [ -f "$f" ] && rm -f "$f" && echo "Removed what was left: $f (the maintenance page and the paused background)."
        done
      fi
    done
    exit 0 ;;
  console)        shift; console "$@"; exit 0 ;;
  cleanup)        shift; cleanup "$@"; exit 0 ;;
  clean-run|clean-debug|clean-restart|clean-restart-full-test)
    # cleanup --all --yes, init, then up or debug: each as its own run of this script (own log);
    # clean-restart brings the running containers down first; clean-restart-full-test then waits up to an hour more for
    # the sample data and runs test full with the options given (D1013)
    # the kind is the first word that is not an option; --certificate or --password passed on to init (R11.2)
    kind=laptop; modes=""
    for a in "${@:2}"; do
      case "$a" in --certificate|--password) modes="$modes $a" ;; --*) ;; *) [ "$kind" = laptop ] && kind="$a" ;; esac
    done
    last=up; [ "$CMD" = clean-debug ] && last=debug
    [ "$CMD" = clean-restart-full-test ] && WAIT_ALL=1
    steps=("cleanup --all --yes" "init $kind$modes" "$last${WAIT_ALL:+ --wait-all}")
    if [ "$CMD" = clean-restart ] || [ "$CMD" = clean-restart-full-test ]; then
      if [ -f "$ENV_FILE" ]; then steps=("down" "${steps[@]}")
      else echo "No $ENV_FILE yet: nothing running to bring down; going straight to clean-run."; fi
    fi
    if [ "$CMD" = clean-restart-full-test ]; then
      # first of all, before anything is brought down or scanned: may this user use Docker? (D1296: "it should be very
      # first thing", "so that someone can fix and go away")
      EAX_TYPED=./eax.sh "$BASH" ./eaxpy.sh docker-abilities || { err "Docker cannot be used here as above; $CMD did not start (nothing was touched)."; exit 1; }
    fi
    export EAX_BUILD_PULL=1   # the last step builds on fresh base images (R3.12, D673)
    # no full test running here: a clean command would wipe what it uses (D1357; the server, 30 Dec 2026: three at once)
    EAX_TYPED=./eax.sh "$BASH" ./eaxpy.sh no-full-test "$CMD" || { err "$CMD did not start: a full test is running here (above); nothing was touched."; exit 1; }
    # what a container (root) left in work/ and logs/ given back to this user first, through Docker, so no sudo is
    # asked: the cleanup deletes it all anyway (D1390; the server, 1 Jan 2027: "work/db owned by root" stopped the start)
    hand_back_root all
    # and may this user write (and so clean) its folders? A root-owned folder in work/ stops the cleanup half-way (D1355)
    "$BASH" ./eaxpy.sh permissions --mine || { err "$CMD did not start: this user may not write where it must (above); nothing was touched. ./eax.sh setup-groups sets it right (D1373)."; exit 1; }
    for step in "${steps[@]}"; do
      if [ "$CMD" = clean-restart-full-test ] && [ "${step%% *}" = up ]; then
        # code coverage set and SonarQube scanned before EA Explorer starts (D1232, D1238); test full does not scan again
        EAX_TYPED=./eax.sh "$BASH" ./eaxpy.sh before-full-up "${@:2}" || true
        export EAX_COVERAGE_FRESH=1
        if [ -f "$WORK_DIR/sonar-before" ]; then
          EAX_SONAR_BEFORE=$(tr -d '\r\n' < "$WORK_DIR/sonar-before"); export EAX_SONAR_BEFORE
          rm -f "$WORK_DIR/sonar-before"
        fi
      fi
      echo; echo "=== ./eax.sh $step"
      # shellcheck disable=SC2086
      "$BASH" "./$(basename "${BASH_SOURCE[0]}")" $step || { err "./eax.sh $step failed; $CMD stopped there."; exit 1; }
    done
    if [ "$CMD" = clean-restart-full-test ]; then
      echo; echo "=== waiting until everything has loaded (the header says All up), then ./eax.sh test full"   # D1097
      wait_all 0
      unset EAX_BUILD_PULL
      targs=(); for a in "${@:2}"; do case "$a" in --certificate|--password) ;; --*) targs+=("$a") ;; esac; done
      echo; echo "=== ./eax.sh test full ${targs[*]}"
      exec "$BASH" "./$(basename "${BASH_SOURCE[0]}")" test full "${targs[@]}"
    fi
    exit 0 ;;
esac

start_log "$@"
if [ -f eaexplorer.env ] && [ ! -f "$ENV_FILE" ]; then
  echo "Found eaexplorer.env in the main folder: it is no longer used. The config now lives in $ENV_FILE."
  echo "Delete the old file and run ./eax.sh init laptop (or copy your changes into $ENV_FILE)."
fi

case "$CMD" in check|up|start-later|debug|status|logs|down|backup|backups|footprint|restore|restores|restore-log|delete-backup|delete-restore|app-backup|restore-model|restore-app|model-backup|project-backup|restore-project|check-backup|stop-backup|services|service|import|update|rollback) assert_docker ;; esac

case "$CMD" in
  init)
    # EA Explorer Lite runs on Windows only for now (owner, 3 Dec 2026: "Lite runs on windows only for now"; D1086)
    for a in "$@"; do [ "$a" = "lite" ] && { err "EA Explorer Lite runs on Windows only for now: on Linux or macOS, ./eax.sh init laptop (EA Explorer for one machine)."; exit 1; }; done
    # R6-C1 (D743): --certificate or --password, asked when neither is given; one Python program for every form (D500)
    rc=0; "$BASH" ./eaxpy.sh "$@" || rc=$?
    [ "$rc" -eq 0 ] && operators_others      # who else may operate it (D1372)
    exit "$rc" ;;
  check)
    docker version --format 'Docker {{.Server.Version}}' || { err "Docker is not running."; exit 1; }
    docker compose version
    [ -f "$ENV_FILE" ] || { err "no $ENV_FILE yet: run ./eax.sh init"; exit 1; }
    echo "Config: $ENV_FILE ($(kind))"
    run_compose config --quiet && echo "Compose configuration is valid."
    ;;
  up)
    shift
    # who may write where, on Linux (D1355): this user's folders and files before anything starts; nothing on Windows
    # or macOS. A place that fails stops the start, with the command that sets it right. What an older release's helper
    # (root) left in work/ and logs/ is given back first (D1398: 19.6.0's work/db, work/dms, work/tests and logs/)
    hand_back_root
    "$BASH" ./eaxpy.sh permissions --mine || { err "EA Explorer was not started: this user may not write where it must (above). ./eax.sh setup-groups sets it right (D1373)."; exit 1; }
    "$BASH" ./eaxpy.sh secrets fill || true      # a newer release's new settings first, their passwords made here (R6)
    # the industry packs first (D584): new or changed files from the pack sources; quick when nothing changed; never fatal
    if [ "$#" -eq 0 ]; then "$BASH" ./eaxpy.sh packs auto || true; fi
    # an upgrade (D230): while a running installation is rebuilt, the proxy shows the maintenance page
    PAGE=""
    if [ "$#" -eq 0 ] && [ ! -f work/proxy/maintenance ] && [ -n "$(compose ps --status running -q proxy 2>/dev/null)" ]; then
      mkdir -p work/proxy; echo upgrade > work/proxy/maintenance; PAGE=1
      echo "Everyone sees the maintenance page until this has finished."
    fi
    if ! up_services "$@"; then
      if [ -n "$PAGE" ]; then rm -f work/proxy/maintenance; fi
      echo "docker compose failed. Collecting diagnostics..."; diagnostics
      err "docker compose failed. Full log with diagnostics: $LOG"; exit 1
    fi
    if [ -n "$PAGE" ]; then rm -f work/proxy/maintenance; fi
    # and the API's folders, which the setup step has just made writable for it (D1353, D1355)
    if ! "$BASH" ./eaxpy.sh permissions --api; then
      err "EA Explorer started, but its API may not write its backups, imports or exports (above): ./eax.sh setup-groups sets it right (D1373), then ./eax.sh up"; exit 1
    fi
    operators_others      # who else may operate it, and how to add them (D1372)
    if [ "$#" -gt 0 ]; then show_part_urls "$@"; else show_urls; show_logins; fi
    ;;
  start-later) start_later ;;
  debug)
    shift
    "$BASH" ./eaxpy.sh secrets fill || true      # a newer release's new settings (R6)
    if [ "$#" -eq 0 ]; then "$BASH" ./eaxpy.sh packs auto || true; fi        # the industry packs first (D584)
    if ! up_services "$@"; then echo "docker compose up failed; recording what is running anyway."; fi
    diagnostics
    if [ "$#" -gt 0 ]; then show_part_urls "$@"; else show_urls; show_logins; fi
    watch_containers "$@"
    ;;
  status)  heading "EA Explorer $(release), build $(build_id)"
           _ps=$(compose ps -a) || { echo "docker compose failed. Collecting diagnostics..."; diagnostics; err "docker compose failed. Full log with diagnostics: $LOG"; exit 1; }
           printf '%s\n' "$_ps" | colour_status; show_filesystems
           "$BASH" ./eaxpy.sh status problems || true ;;   # every problem with its error code and what to do (R7.9, D787)
  logs)    shift; compose logs -f --tail=100 "$@" || true ;;
  down)    run_compose down; remove_extras ;;
  backup)  service_on backups || { err "backups are switched off: ./eax.sh service backups on"; exit 1; }
           shift; backup_helpers; compose exec ops python3 /app/ops.py backup "$@" ;;
  backups) shift; backup_helpers; compose exec ops python3 /app/ops.py list "$@" ;;
  footprint) shift
    if [ "${1:-}" = "--history" ]; then shift; compose exec api python -m eax.resources history "$@"   # R3.5-M8
    else compose exec ops python3 /app/ops.py footprint "$@"; fi ;;   # how much each container takes (R2.22)
  stop-backup) backup_helpers; compose exec ops python3 /app/ops.py stop-backup ;;
  restore-app) shift; compose exec api python -m eax.backups_cli restore-all "$@" ;;
  maintenance)
    case "${2:-}" in
      on) mkdir -p work/proxy; echo maintenance > work/proxy/maintenance
          echo "The maintenance page is shown to everyone until: ./eax.sh maintenance off" ;;
      off) rm -f work/proxy/maintenance; echo "The maintenance page is off." ;;
      status|clear) shift; exec "$BASH" ./eaxpy.sh maintenance "$@" ;;   # what a cut-off backup or DR run left (R5.6)
      *) echo "Usage: ./eax.sh maintenance on|off|status|clear"; exit 2 ;;
    esac ;;
  restore) service_on backups || { err "backups are switched off: ./eax.sh service backups on"; exit 1; }
           shift; VER=$(sed -n 's/^version = "\(.*\)"/\1/p' services/api/version.toml)
           backup_helpers; compose exec ops python3 /app/ops.py restore "$@" --version "$VER" ;;
  restores) backup_helpers; compose exec ops python3 /app/ops.py restores ;;
  databases) compose exec api python -m eax.databases "$@" ;;              # where each database lives (R2.50)
  restore-log|delete-backup|delete-restore) C="$1"; shift; backup_helpers; compose exec ops python3 /app/ops.py "$C" "$@" ;;
  app-backup) shift; compose exec api python -m eax.backups_cli backup "$@" ;;
  import) shift; compose exec api python -m eax.deliveries_cli "$@" ;;
  update) shift; backup_helpers; compose exec ops python3 /app/ops.py update "$@" ;;      # updates (phase 36, D417)
  rollback) shift; backup_helpers; compose exec ops python3 /app/ops.py rollback "$@" ;;
  restore-model) shift; compose exec api python -m eax.backups_cli restore "$@" ;;
  model-backup|project-backup|restore-project) C="$1"; shift; compose exec api python -m eax.backups_cli "$C" "$@" ;;   # D970
  check-backup) shift; compose exec api python -m eax.backups_cli check "$@" ;;                                         # D968
  test) shift                                                              # the self-test (phase 36.1, D367, D529)
        case " $* " in *" --build "*)                                          # only build the runner image (D570)
          echo "Building the test runner (about 1.5 GB, 5 to 15 minutes the first time): base image, Python packages, Chromium, scanners."
          test_runner && echo "The test runner is ready."; exit $? ;;
        esac
        if [ "${1:-}" = "clean" ]; then shift                                 # delete every test run's data (R2.0.1, D593)
          compose exec api python -m eax.testing.cli clean all "$@"; exit $?
        fi
        if [ "${1:-}" = "delete" ]; then shift                                # delete test results for good (R2.43)
          compose exec api python -m eax.testing.cli delete "$@"; exit $?
        fi
        if [ "${1:-}" = "prune" ] || [ "${1:-}" = "summary" ]; then WHAT="$1"; shift   # only the detailed files (D825)
          compose exec api python -m eax.testing.cli "$WHAT" "$@"; exit $?
        fi
        if [ "${1:-}" = "api" ]; then shift                                   # the API test harness: one call (R3.16)
          compose exec api python -m eax.testing.cli api "$@"; exit $?
        fi
        if [ "${1:-}" = "watch" ]; then case " $* " in *" --browser "*)    # the live view in a browser (R5.20)
          RUN=""; for a in "$@"; do case "$a" in *[!0-9]*|"") ;; *) RUN="/$a" ;; esac; done
          H=$(setting EAX_HOSTNAME localhost); P=$(setting EAX_HTTPS_PORT 443); [ "$P" = 443 ] && P="" || P=":$P"
          URL="https://$H$P/#/admin/self-test/watch$RUN"; echo "The live view: $URL"
          [ -n "${EAX_NO_BROWSER:-}" ] && exit 0
          if [ "$(uname)" = Darwin ]; then open "$URL"; elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$URL" >/dev/null 2>&1 || true; fi
          exit 0 ;; esac
        fi
        if [ "${1:-}" = "watch" ] || [ "${1:-}" = "stop" ]; then WHAT="$1"; shift   # follow a run live, or stop it (R3.2)
          compose exec api python -m eax.testing.cli "$WHAT" "$@"; exit $?
        fi
        READ=""
        for a in "$@"; do case "$a" in --status|--last|--report|--fixtures|--clean) READ="${a#--}" ;; esac; done
        if [ -n "$READ" ]; then
          REST=""; for a in "$@"; do [ "$a" = "--$READ" ] || REST="$REST $a"; done
          # shellcheck disable=SC2086
          compose exec api python -m eax.testing.cli "$READ" $REST
        else
          echo "Preparing the test runner... (the first time about 5 to 15 minutes; seconds when it is current)"   # D584
          test_runner || { err "the test runner could not be built or pulled."; exit 1; }
          VER=$(sed -n 's/^version = "\(.*\)"/\1/p' services/api/version.toml)
          backup_helpers; compose exec ops python3 /app/ops.py test "$@" --version "$VER"
        fi ;;
  standby)                                                                 # the database standby (phase 36.3, D527)
    case "${2:-status}" in
      status) compose exec db psql -U postgres -c "SELECT client_addr, state, sync_state, replay_lag FROM pg_stat_replication"
              compose exec db-standby psql -U postgres -c "SELECT pg_is_in_recovery() AS following_the_primary, now() - pg_last_xact_replay_timestamp() AS behind_by" ;;
      promote) echo "The standby becomes the primary: it stops following and accepts changes. Then set EAX_DB_HOST=db-standby (or the standby's host) and run ./eax.sh up."
               printf "Type PROMOTE to go on: "; read -r ans; [ "$ans" = "PROMOTE" ] || { echo "Nothing changed."; exit 1; }
               compose exec -u postgres db-standby pg_ctl promote -D /var/lib/postgresql/data ;;
      *) echo "Usage: ./eax.sh standby status|promote"; exit 2 ;;
    esac ;;
  services) show_services ;;
  service) set_service "${2:-}" "${3:-}" ;;
  servers)
    if [ -z "${2:-}" ]; then echo "API and job servers wanted: $(api_servers) (EAX_API_SERVERS). Running:"; compose ps api
    else
      case "$2" in ''|*[!0-9]*) echo "Usage: ./eax.sh servers <1 to 16>"; exit 1 ;; esac
      if [ "$2" -lt 1 ] || [ "$2" -gt 16 ]; then echo "Usage: ./eax.sh servers <1 to 16>"; exit 1; fi
      mkdir -p "$WORK_DIR/config-history"
      cp -p "$ENV_FILE" "$WORK_DIR/config-history/eaexplorer.env.$(date -u +%Y%m%d-%H%M%S).${USER:-console}.servers-$2"
      if grep -qE '^\s*EAX_API_SERVERS\s*=' "$ENV_FILE"; then sed -i.bak -E "s/^\s*EAX_API_SERVERS\s*=.*/EAX_API_SERVERS=$2/" "$ENV_FILE" && rm -f "$ENV_FILE.bak"
      else printf '\n# ---- API and job servers (D249)\nEAX_API_SERVERS=%s\n' "$2" >> "$ENV_FILE"; fi
      echo "Running $2 API and job server(s); stopping a server lets the jobs it runs finish first."
      compose up -d --no-deps --no-recreate --scale "api=$2" api
    fi ;;
  url)     show_urls; show_logins ;;
  logins)  [ -f "$ENV_FILE" ] || { err "no $ENV_FILE yet: run ./eax.sh init first."; exit 1; }   # a server too (D975)
           shift; exec "$BASH" ./eaxpy.sh logins "$@" ;;
  trust)   [ -f "$ENV_FILE" ] || { err "no $ENV_FILE yet: run ./eax.sh init first."; exit 1; }; trust "${2:-}" ;;
  *)       err "$(unknown_command "$CMD")"; exit 1 ;;
esac
echo "Log: $LOG"
