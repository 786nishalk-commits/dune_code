#!/bin/bash
# Installs / updates the Dune Code website at https://dunecode.qa (and www) on this server.
set -e
SITE=/var/www/dunecode
REPO=https://github.com/786nishalk-commits/dune_code/archive/refs/heads/main.tar.gz
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"

echo "1/3  Downloading the latest website files..."
TMP=$(mktemp -d)
curl -fsSL "$REPO" | tar xz -C "$TMP"
$SUDO mkdir -p "$SITE"
$SUDO rm -rf "$SITE"/*
$SUDO cp -r "$TMP"/dune_code-main/website/. "$SITE"/
$SUDO chmod -R a+rX "$SITE"
rm -rf "$TMP"
echo "     Files are in $SITE"

echo "2/3  Adding the site to Caddy..."
CF=/etc/caddy/Caddyfile
if [ ! -f "$CF" ]; then
  echo "     Could not find $CF. Send this message to Claude:"; ls /etc/caddy 2>&1; docker ps --format '{{.Names}} {{.Image}}' 2>/dev/null | grep -i caddy; exit 1
fi
if grep -q "^dunecode.qa" "$CF"; then
  echo "     Already in Caddy (nothing to add)."
else
  $SUDO cp "$CF" "$CF.bak.$(date +%s)"
  $SUDO tee -a "$CF" >/dev/null <<'CADDY'

dunecode.qa {
	root * /var/www/dunecode
	encode gzip
	file_server
	header /img/* Cache-Control "public, max-age=604800"
	header /samples/img/* Cache-Control "public, max-age=604800"
}

www.dunecode.qa {
	redir https://dunecode.qa{uri} permanent
}
CADDY
  echo "     Added dunecode.qa and www.dunecode.qa"
fi

echo "3/3  Reloading Caddy..."
$SUDO caddy validate --config "$CF" --adapter caddyfile >/dev/null
$SUDO systemctl reload caddy
echo ""
echo "Done. Open https://dunecode.qa (first visit may take a minute while the security certificate is issued)."
