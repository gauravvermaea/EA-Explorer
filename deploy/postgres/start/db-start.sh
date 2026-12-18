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
echo "db-start: cache memory${said:- as PostgreSQL's own defaults (shared_buffers 128MB, effective_cache_size 4GB)}"
exec docker-entrypoint.sh "$@"
