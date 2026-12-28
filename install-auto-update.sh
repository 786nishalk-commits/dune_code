#!/bin/bash
# Installs a small updater on the server. Every 30 minutes it copies new website files from GitHub to dunecode.qa.
# It only copies web files (pages, pictures, fonts). It never runs anything it downloads, and never touches the ERP or the server settings.
# Turn it off:  systemctl disable --now dunecode-web.timer
set -euo pipefail
[ "$(id -u)" -eq 0 ] || { echo "Please run this as root."; exit 1; }
cat > /usr/local/bin/dunecode-web-update <<'UPD'
#!/bin/bash
set -euo pipefail
SITE=${SITE:-/var/www/dunecode}
REPO=${REPO:-https://github.com/786nishalk-commits/dune_code/archive/refs/heads/main.tar.gz}
CHECK=${CHECK:-https://dunecode.qa/}
STATE=${STATE:-/var/lib/dunecode-web}
mkdir -p "$STATE"; exec 9>"$STATE/lock"; flock -n 9 || exit 0
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
curl -fsSL --max-time 120 --max-filesize 100000000 "$REPO" -o "$TMP/s.tgz"
mkdir "$TMP/x"; tar xzf "$TMP/s.tgz" -C "$TMP/x" --no-same-owner --no-same-permissions
SRC="$TMP/x/dune_code-main/website"
stop(){ echo "Not updated: $1. The live website stays as it was."; exit 1; }
[ -d "$SRC" ] || stop "no website folder"
# only plain web files are allowed
BAD=$(find "$SRC" ! -type d ! -type f -print -quit); [ -z "$BAD" ] || stop "unexpected link or device"
BAD=$(find "$SRC" -type f ! -regex '.*\.\(html\|css\|js\|webp\|png\|svg\|woff2\|xml\|txt\)' -print -quit); [ -z "$BAD" ] || stop "unexpected file type"
for f in index.html ar/index.html erp/app.js blog/index.html 404.html sitemap.xml; do [ -s "$SRC/$f" ] || stop "$f is missing"; done
grep -q '</html>' "$SRC/index.html" && grep -q '97455991172' "$SRC/index.html" || stop "home page looks incomplete"
SUM=$(cd "$SRC" && find . -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)
[ "$SUM" = "$(cat "$STATE/current" 2>/dev/null || true)" ] && exit 0
rm -rf "$SITE.new"; cp -r "$SRC" "$SITE.new"
find "$SITE.new" -type d -exec chmod 755 {} +; find "$SITE.new" -type f -exec chmod 644 {} +
rm -rf "$SITE.old"; [ -d "$SITE" ] && mv "$SITE" "$SITE.old"; mv "$SITE.new" "$SITE"
sleep 1
if ! curl -fsSL --max-time 20 "$CHECK" | grep -q '97455991172'; then
  if [ -d "$SITE.old" ]; then rm -rf "$SITE.bad"; mv "$SITE" "$SITE.bad"; mv "$SITE.old" "$SITE"; fi
  stop "the site did not open after the update, previous version restored"
fi
echo "$SUM" > "$STATE/current"; echo "Website updated $(date -u +'%F %H:%M') UTC"
UPD
chmod 755 /usr/local/bin/dunecode-web-update
cat > /etc/systemd/system/dunecode-web.service <<'S'
[Unit]
Description=Dune Code website update
After=network-online.target
[Service]
Type=oneshot
ExecStart=/usr/local/bin/dunecode-web-update
S
cat > /etc/systemd/system/dunecode-web.timer <<'S'
[Unit]
Description=Check for Dune Code website updates every 30 minutes
[Timer]
OnBootSec=5min
OnUnitActiveSec=30min
RandomizedDelaySec=60
[Install]
WantedBy=timers.target
S
systemctl daemon-reload
echo "Updating the website now..."
/usr/local/bin/dunecode-web-update
systemctl enable --now dunecode-web.timer >/dev/null 2>&1
echo ""
echo "Done. Website updates now install by themselves every 30 minutes."
