#!/bin/sh
# The database's start (D1229): PostgreSQL's memory for its cache, as set on System Admin > Health and monitoring > Containers (db),
# kept in the config file and written by EA Explorer to work/db/memory.env (mounted read-only at /eax-db). Each number,
# when it is there and in range, is added to the command as -c shared_buffers=<n>MB and -c effective_cache_size=<n>MB;
# when the file says nothing (a laptop, Lite and the Lab), PostgreSQL starts exactly as before, with its own defaults
# (128 MB and 4 GB). Then the image's own start (docker-entrypoint.sh), which makes the database the first time and runs
# PostgreSQL as its own user. Plain sh: the postgres image is Alpine, with no bash.
set -eu
said=""
if [ -f /eax-db/memory.env ]; then
  while IFS='=' read -r key value || [ -n "${key:-}" ]; do
    value="$(printf '%s' "${value:-}" | tr -d '\r ')"
    case "$value" in ''|*[!0-9]*) continue ;; esac
    case "$key" in
      EAX_DB_SHARED_BUFFERS_MB)
        if [ "$value" -ge 128 ] && [ "$value" -le 65536 ]; then set -- "$@" -c "shared_buffers=${value}MB"; said="$said shared_buffers=${value}MB"; fi ;;
      EAX_DB_EFFECTIVE_CACHE_SIZE_MB)
        if [ "$value" -ge 128 ] && [ "$value" -le 262144 ]; then set -- "$@" -c "effective_cache_size=${value}MB"; said="$said effective_cache_size=${value}MB"; fi ;;
    esac
  done < /eax-db/memory.env
fi
# Certificate mode (R6-C1): PostgreSQL keeps the certificate, the authority and the revocation list it read at its start.
# The setup service writes new ones at every start of EA Explorer and eax certs renew when they are due, while the
# database may go on running: then the API was refused ("ssl/tls alert certificate expired", 24 Dec 2026). So, when they
# are here, a watcher looks every minute and tells PostgreSQL to read them again when any of them changed (a reload:
# nobody is signed out). It runs as long as the database and never stops it; PostgreSQL is process 1 after the exec below.
if [ -f /eax-certs/crl.pem ] || [ -f /eax-certs/server.crt ]; then
  (
    set +e
    look() { cat /eax-certs/server.crt /eax-certs/ca.crt /eax-certs/crl.pem 2>/dev/null | cksum; }
    seen="$(look)"
    while :; do
      sleep 60
      now="$(look)"
      if [ "$now" != "$seen" ]; then
        if kill -HUP 1 2>/dev/null; then
          echo "db-start: the certificates or the revocation list changed: PostgreSQL told to read them again"
          seen="$now"
        fi
      fi
    done
  ) &
  echo "db-start: certificate mode: watching the certificates and the revocation list (read again when they change)"
fi
echo "db-start: cache memory${said:- as PostgreSQL's own defaults (shared_buffers 128MB, effective_cache_size 4GB)}"
exec docker-entrypoint.sh "$@"
