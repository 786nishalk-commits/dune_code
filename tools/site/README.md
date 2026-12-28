# Website rules (dunecode.qa)
- `website/` is the live site and the only source of truth. English is at the root, Arabic is the same path under `ar/`. Change both languages together.
- `install-auto-update.sh` puts new versions on the server. A push to `main` can be live within 30 minutes.
- Before every push run `python3 tools/site/check.py`. It must report 0 problems.
- New page: add canonical, hreflang (en, ar, x-default), description, one h1, sitemap entry, and links from related pages.
- Only html, css, js, webp, png, svg, woff2, xml and txt files are allowed in `website/`.
- Phone and WhatsApp: +974 5599 1172. Email: sales@dunecode.qa.
- Never invent clients, reviews, numbers, prices or promises. Samples and ERP data are demos and must say so.
- No outside scripts, fonts or pictures (the security policy blocks them).
- Do not write private business notes in this repository. It is public.

# Social pictures
- `python3 tools/social/make.py spec.json out.jpg` makes a branded picture (three styles: photo, screen, list; English or Arabic).
- Only approved pictures go in `social/` (named YYYY-MM-DD-n.jpg). Their public address is https://raw.githubusercontent.com/786nishalk-commits/dune_code/main/social/NAME.jpg
