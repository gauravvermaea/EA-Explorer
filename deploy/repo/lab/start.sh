#!/usr/bin/env bash
# The Lab's codespace (Release 19, D1171): EA Explorer to try in the browser. Run by .devcontainer/lab/devcontainer.json:
#   bash lab/start.sh create   once, when the codespace is made: the Lab's config (eax init lab), then start
#   bash lab/start.sh start    at every start of the codespace: the codespace's addresses, then start
# The config's passwords are made strong and random by eax and never shown; nothing here holds one.
set -euo pipefail
cd "$(dirname "$0")/.."
export EAX_NONINTERACTIVE=1
eax() { ./eaxpy.sh "$@"; }

# Docker in the codespace takes a moment to start
for _ in $(seq 1 60); do docker info >/dev/null 2>&1 && break; sleep 2; done
docker info >/dev/null 2>&1 || { echo "Docker is not running in this codespace: rebuild the codespace."; exit 1; }

[ -f work/eaexplorer.env ] || eax init lab

# the codespace's own addresses (GitHub's https, private to you): the screens, Reports and Documents
if [ -n "${CODESPACE_NAME:-}" ]; then
  domain="${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  screens="https://${CODESPACE_NAME}-8000.${domain}"
  reports="https://${CODESPACE_NAME}-8001.${domain}"
  docs="https://${CODESPACE_NAME}-8002.${domain}"
  sed -i -e "s#^EAX_LAB_SCREENS_URL=.*#EAX_LAB_SCREENS_URL=${screens}#" \
         -e "s#^EAX_LAB_REPORTS_URL=.*#EAX_LAB_REPORTS_URL=${reports}#" \
         -e "s#^EAX_LAB_DOCS_URL=.*#EAX_LAB_DOCS_URL=${docs}#" work/eaexplorer.env
else
  screens="http://localhost:8000"
fi

echo "Starting EA Explorer (the first time takes several minutes: the images are fetched and the sample data loaded)..."
eax up --wait-all
echo
echo "EA Explorer is ready: ${screens}"
echo "(the Ports tab has it too: EA Explorer, Reports and Documents). See lab/README.md."
echo "When you are done, delete this codespace on GitHub: it keeps using your free storage until you do."
