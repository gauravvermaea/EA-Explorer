#!/bin/bash
# Documents' (Mayan EDMS) start (R6-F1, D745): every {{EAX_...}} placeholder in its MAYAN_* settings is filled from the
# secret file of that name (Docker secrets under /run/secrets), in this process only, then Mayan's own start. Mayan
# has no *_FILE settings; this way docker inspect and the container's settings show the placeholders, never the
# passwords. Mounted read-only at /eax-secrets.
set -eu
shopt -u patsub_replacement 2>/dev/null || true   # an & in a password stays an &
for f in /run/secrets/EAX_*; do
  [ -f "$f" ] || continue
  name="${f##*/}"
  value="$(< "$f")"
  for var in $(compgen -e); do
    case "$var" in
      MAYAN_*)
        current="${!var}"
        if [[ "$current" == *"{{$name}}"* ]]; then
          export "$var=${current//"{{$name}}"/$value}"
        fi
        ;;
    esac
  done
done
for var in $(compgen -e); do
  case "$var" in MAYAN_*) if [[ "${!var}" == *"{{EAX_"* ]]; then echo "mayan-start: $var still has a placeholder: its secret file is missing" >&2; fi ;; esac
done
# Documents' processes (D1228): set on System Admin > Jobs, kept in the config file and written by EA Explorer to
# work/dms/workers.env (mounted read-only at /eax-dms). A whole number in range wins over the compose file's own.
if [ -f /eax-dms/workers.env ]; then
  while IFS='=' read -r key value; do
    case "$key" in
      EAX_MAYAN_WEB_WORKERS)
        if [[ "$value" =~ ^[0-9]+$ ]] && [ "$value" -ge 1 ] && [ "$value" -le 16 ]; then export MAYAN_GUNICORN_WORKERS="$value"; fi ;;
      EAX_MAYAN_WORKER_CONCURRENCY)
        if [[ "$value" =~ ^[0-9]+$ ]] && [ "$value" -le 16 ]; then
          export MAYAN_WORKER_A_CONCURRENCY="$value" MAYAN_WORKER_B_CONCURRENCY="$value" MAYAN_WORKER_C_CONCURRENCY="$value"
        fi ;;
    esac
  done < <(tr -d '\r' < /eax-dms/workers.env)
fi
echo "mayan-start: web workers ${MAYAN_GUNICORN_WORKERS:-(the image default)}; background workers A, B and C: ${MAYAN_WORKER_A_CONCURRENCY:-(the image default)} process(es) each (0: one per CPU core)"
ENTRY="$(command -v entrypoint.sh || echo /usr/local/bin/entrypoint.sh)"
exec "$ENTRY" "$@"
