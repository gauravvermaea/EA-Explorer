#!/bin/sh
# The Reports server (the reports service): the report content loads in the background (reports-content.sh, its output
# in this container's log), and the server starts at once (R2.39).
# the passwords and keys as files of their own (Docker secrets under /run/secrets, R6-F1, D745): read into this
# process's environment only, never the container's settings (docker inspect shows none)
for _f in /run/secrets/EAX_*; do
  [ -f "$_f" ] || continue
  _n=$(basename "$_f")
  _v=$(cat "$_f")
  [ -n "$_v" ] && export "$_n=$_v"
done
unset _f _n _v
# its web workers (D1228): EAX_REPORTS_WORKERS in the config file, else the image's own setting, else one
if [ -n "${EAX_REPORTS_WORKERS:-}" ]; then export SERVER_WORKER_AMOUNT="$EAX_REPORTS_WORKERS"; fi
sh /app/eax/reports-content.sh 2>&1 | sed -u 's/^/[content] /' &   # -u: each line in the log at once

# Superset's own start script, wherever this image keeps it
for s in /usr/bin/run-server.sh /app/docker/entrypoints/run-server.sh; do
  if [ -x "$s" ]; then exec "$s"; fi
done
exec gunicorn --bind "0.0.0.0:${SUPERSET_PORT:-8088}" --workers "${SERVER_WORKER_AMOUNT:-1}" --worker-class gthread \
  --threads 20 --timeout "${GUNICORN_TIMEOUT:-60}" --limit-request-line 0 --limit-request-field_size 0 \
  "superset.app:create_app()"
