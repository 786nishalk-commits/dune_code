"""Offline check of website/. Run: python3 tools/site/check.py  (exit 1 when something is wrong)"""
import re, sys, json, html
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "website"
B = "https://dunecode.qa/"
bad = []
pages = sorted(R.rglob("*.html"))
sm = set(re.findall(r"<loc>(.*?)</loc>", (R / "sitemap.xml").read_text()))
titles = {}
url = lambda p: B + re.sub(r"index\.html$", "", p.relative_to(R).as_posix())
for f in pages:
    s = f.read_text(encoding="utf8"); n = f.relative_to(R).as_posix()
    E = lambda m: bad.append(f"{n}: {m}")
    for m in re.findall(r'(?:href|src)="([^"#]+)', s):
        if re.match(r"(https?:|mailto:|tel:|data:|about:|')", m) or "$" in m or "+" in m: continue
        t = m.split("?")[0]
        q = R / t[1:] if t[0] == "/" else f.parent / t
        if not q.exists(): E(f"broken link {m}")
    if "30203754" in s.replace(" ", ""): E("old phone number")
    for x in re.findall(r"wa\.me/(\d+)", s):
        if x != "97455991172": E(f"wrong WhatsApp number {x}")
    for x in re.findall(r'ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(x)
        except ValueError: E("structured data is not valid")
    if n == "404.html" or "samples/" in n or n.startswith("google"): continue  # google*.html proves ownership, never delete it
    t = re.search("<title>(.*?)</title>", s); d = re.search('name="description" content="(.*?)"', s)
    if not t: E("no title")
    else:
        t = html.unescape(t[1])
        if len(t) > 75: E(f"title too long ({len(t)})")
        if t in titles: E("same title as " + titles[t])
        titles[t] = n
    if not d: E("no description")
    elif len(d[1]) > 170: E("description too long")
    if len(re.findall(r"<h1", s)) != 1 and "erp/" not in n: E("needs exactly one h1")
    if s.count('rel="alternate" hreflang') < 3 and s.count("rel=\"alternate\"") < 3: E("language links missing")
    if url(f) not in sm: E("not in sitemap")
    o = R / n[3:] if n.startswith("ar/") else R / "ar" / n
    if not o.exists(): E("no page in the other language")
    if re.search(r"<img(?![^>]*\balt=)", s): E("picture without alt")
for u in sm:
    p = u.replace(B, ""); p = p + "index.html" if p == "" or p.endswith("/") else p
    if not (R / p).exists(): bad.append("sitemap lists a missing page: " + u)
print(f"{len(pages)} pages, {len(sm)} in sitemap, {len(bad)} problems"); print("\n".join(bad)); sys.exit(bool(bad))
