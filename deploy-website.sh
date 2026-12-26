#!/bin/bash
# Installs / updates the Dune Code website at https://dunecode.qa (and www) on this server.
# Safe to run again at any time. The ERP at erp.dunecode.qa is not touched.
set -euo pipefail
SITE=${SITE:-/var/www/dunecode}
CF=${CF:-/etc/caddy/Caddyfile}
REPO=${REPO:-https://github.com/786nishalk-commits/dune_code/archive/refs/heads/main.tar.gz}
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"

echo "1/3  Downloading the latest website files..."
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
curl -fsSL "$REPO" | tar xz -C "$TMP"
SRC="$TMP/dune_code-main/website"
[ -s "$SRC/index.html" ] || { echo "     Download looks incomplete. Nothing was changed."; exit 1; }
$SUDO mkdir -p "$(dirname "$SITE")"
$SUDO rm -rf "$SITE.new" "$SITE.old"
$SUDO cp -r "$SRC" "$SITE.new"
$SUDO chmod -R a+rX "$SITE.new"
[ -d "$SITE" ] && $SUDO mv "$SITE" "$SITE.old"
$SUDO mv "$SITE.new" "$SITE"
echo "     Files are in $SITE (the previous version is kept in $SITE.old)"

echo "2/3  Updating the web server settings..."
if [ ! -f "$CF" ]; then
  echo "     Could not find $CF. Send this message to Claude."; exit 1
fi
python3 - "$CF" "$SITE" > "$TMP/Caddyfile" <<'PY'
import sys
cf, site = sys.argv[1:3]
out, skip = [], False
for line in open(cf, encoding="utf8").read().split("\n"):
    # remove only our own two website blocks, wherever they are
    if line.rstrip() in ("dunecode.qa {", "www.dunecode.qa {"):
        skip = True
        continue
    if skip:
        if line.startswith("}"):
            skip = False
        continue
    out.append(line)
text = "\n".join(out).rstrip("\n")
print(text + """

dunecode.qa {
	root * %s
	encode zstd gzip
	file_server
	header {
		Strict-Transport-Security "max-age=31536000"
		X-Content-Type-Options "nosniff"
		X-Frame-Options "SAMEORIGIN"
		Referrer-Policy "strict-origin-when-cross-origin"
		Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=()"
		Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; frame-src 'self'; frame-ancestors 'self'; object-src 'none'; base-uri 'self'; form-action 'self'"
		?Cache-Control "no-cache"
		-Server
	}
	@media path *.webp *.png *.svg *.woff2
	header @media Cache-Control "public, max-age=604800"
	handle_errors {
		rewrite * /404.html
		file_server
	}
}

www.dunecode.qa {
	redir https://dunecode.qa{uri} permanent
}""" % site)
PY
if ! caddy validate --config "$TMP/Caddyfile" --adapter caddyfile >"$TMP/log" 2>&1; then
  echo "     The new settings did not pass the check, so the old ones stay in place. Send this to Claude:"; tail -3 "$TMP/log"; exit 1
fi
if ! cmp -s "$TMP/Caddyfile" "$CF"; then
  $SUDO cp "$CF" "$CF.bak.$(date +%s)"
  $SUDO cp "$TMP/Caddyfile" "$CF"
fi

echo "3/3  Reloading the web server..."
${RELOAD:-$SUDO systemctl reload caddy}
echo ""
echo "Done. Open https://dunecode.qa"
