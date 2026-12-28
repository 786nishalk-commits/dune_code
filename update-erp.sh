#!/bin/bash
# Updates the Dune Code ERP app (logo, print designs, stamp) without rebuilding ERPNext.
# Takes a database backup first and goes back to the previous version if something fails.
set -Eeuo pipefail
IMAGE=${IMAGE:-dunecode/erp:latest}; SITE=${SITE:-frontend}
REPO=${REPO:-https://github.com/786nishalk-commits/dune_code/archive/refs/heads/main.tar.gz}
DIR=${DIR:-$HOME/frappe_docker}; YML=${YML:-pwd.yml}
say(){ echo ""; echo "$*"; }
[ -f "$DIR/$YML" ] || { echo "Could not find $DIR/$YML. Send this message to Claude."; exit 1; }
cd "$DIR"; DC="docker compose -f $YML"
erp(){ $DC exec -T backend "$@" </dev/null; }  # </dev/null: never read the rest of this script as input
docker image inspect "$IMAGE" >/dev/null 2>&1 || { echo "Could not find the ERP image $IMAGE. Send this message to Claude."; exit 1; }
erp bench --site "$SITE" list-apps | grep -q dune_code || { echo "The ERP is not running, or dune_code is not installed. Nothing was changed."; exit 1; }

say "1/5  Backing up the ERP database..."
erp bench --site "$SITE" backup

say "2/5  Downloading the update..."
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
curl -fsSL "$REPO" | tar xz -C "$TMP" --no-same-owner
SRC="$TMP/dune_code-main"
[ -s "$SRC/dune_code/hooks.py" ] && [ -s "$SRC/dune_code/print_utils.py" ] || { echo "Download looks incomplete. Nothing was changed."; exit 1; }
rm -rf "$SRC/website" "$SRC/social"
cat > "$TMP/Dockerfile" <<'D'
ARG BASE
FROM ${BASE}
USER root
COPY --chown=frappe:0 dune_code-main/ /home/frappe/frappe-bench/apps/dune_code/
RUN cd /home/frappe/frappe-bench && chmod -R g=u apps/dune_code && \
  for a in assets sites/assets; do if [ -d "$a/dune_code" ] && [ ! -L "$a/dune_code" ]; then cp -r apps/dune_code/dune_code/public/. "$a/dune_code/"; fi; done
USER frappe
D

say "3/5  Preparing the new version..."
OLD=$(docker image inspect -f '{{.Id}}' "$IMAGE")
docker tag "$OLD" dunecode/erp:previous
docker build -q --build-arg BASE=dunecode/erp:previous -t "$IMAGE" -f "$TMP/Dockerfile" "$TMP" >/dev/null

back(){ trap - ERR; say "Something went wrong. Going back to the previous version..."; docker tag "$OLD" "$IMAGE"; $DC up -d; sleep 15; erp bench --site "$SITE" clear-cache || true; echo "The previous version is running again. Send everything above to Claude."; exit 1; }
trap 'rm -rf "$TMP"; back' ERR

say "4/5  Restarting the ERP (about one minute)..."
$DC up -d
for i in $(seq 1 40); do erp bench --site "$SITE" list-apps >/dev/null 2>&1 && break; [ "$i" = 40 ] && back; sleep 3; done

say "5/5  Applying the changes..."
erp bench --site "$SITE" migrate
erp bench --site "$SITE" clear-cache
erp bench --site "$SITE" clear-website-cache
trap 'rm -rf "$TMP"' ERR
$DC restart backend frontend queue-short queue-long scheduler websocket >/dev/null 2>&1 || $DC restart >/dev/null
docker image prune -f >/dev/null 2>&1 || true
say "Done. Open https://erp.dunecode.qa and press Ctrl + Shift + R."
