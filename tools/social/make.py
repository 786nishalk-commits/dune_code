"""Makes a branded 1080x1350 social picture.
python3 tools/social/make.py spec.json out.jpg
spec: {"style":"photo|screen|list","lang":"en|ar","title":"...","text":"...","image":"samples/img/loaded.webp","items":["..."]}
image is a path inside website/. Needs playwright with chromium."""
import sys, json, html, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
W = Path(__file__).resolve().parents[2] / "website"
def page(s):
    e = html.escape; ar = s.get("lang") == "ar"; st = s["style"]; dark = st == "list"
    img = (W / s["image"]).as_uri() if s.get("image") else ""
    T = f'<h1>{e(s["title"])}</h1>' + (f'<p>{e(s["text"])}</p>' if s.get("text") else "")
    if st == "photo": body = f'<div class="ph" style="background-image:url({img})"></div><div class="tx">{T}</div>'
    elif st == "screen": body = f'<div class="tx">{T}</div><div class="sc"><img src="{img}"></div>'
    else: body = f'<div class="tx">{T}<ul>' + "".join(f"<li><b>✓</b><span>{e(i)}</span></li>" for i in s["items"]) + "</ul></div>"
    return f'''<!DOCTYPE html><html lang="{"ar" if ar else "en"}" dir="{"rtl" if ar else "ltr"}"><meta charset="utf-8"><link rel="stylesheet" href="{(W/"fonts/fonts.css").as_uri()}"><style>
*{{box-sizing:border-box;margin:0}}html{{width:1080px;height:1350px;overflow:hidden}}body{{width:1080px;height:1350px;position:relative;overflow:clip;font-family:Inter;background:{"#0D1422" if dark else "#F7F9FB"};color:{"#fff" if dark else "#0D1422"}}}
h1{{font:700 {82 if st!="photo" else 74}px/{1.3 if ar else 1.06} "Space Grotesk";letter-spacing:{0 if ar else "-.035em"};text-wrap:balance}}p{{font-size:34px;line-height:{1.7 if ar else 1.45};color:{"#A9BACB" if dark else "#4B5A6E"};margin-top:26px;max-width:880px;text-wrap:pretty}}
.tx{{padding:80px 80px 0}}.ph{{height:690px;background-size:cover;background-position:center}}.photo .tx{{padding-top:56px}}
.sc{{position:absolute;inset-inline-start:80px;inset-inline-end:-150px;top:600px;height:560px;border-radius:28px;overflow:hidden;box-shadow:0 40px 90px -30px rgba(13,20,34,.45);background:#fff}}.sc img{{width:100%;height:100%;object-fit:cover;object-position:{"100%" if ar else "0"} 0}}
ul{{list-style:none;padding:0;margin-top:70px;display:grid;gap:44px}}li{{display:flex;gap:26px;align-items:flex-start;font-size:43px;line-height:1.35;font-weight:500}}li b{{flex:none;width:52px;height:52px;border-radius:50%;background:#41DDCF;color:#0D1422;display:grid;place-items:center;font-size:28px}}
footer{{position:absolute;inset:auto 0 0;height:130px;padding:0 80px;display:flex;align-items:center;justify-content:space-between;direction:ltr;background:{"#0D1422" if dark else "#F7F9FB"};{"border-top:1px solid #26324a" if dark else ""}}}.wm{{font:800 46px/1 Manrope;letter-spacing:-.05em}}.wm{{display:flex;align-items:center}}.wm img{{width:66px;height:66px;margin-right:18px}}.wm i{{font-style:normal;color:{"#41DDCF" if dark else "#14A396"}}}.ct{{font-size:28px;font-weight:600}}
</style><body class="{st}">{body}<footer><div class="wm"><img src="{(W/"icon.svg").as_uri()}">dune<i>code</i></div><div class="ct">+974 5599 1172 &nbsp; dunecode.qa</div></footer></body></html>'''
async def main(spec, out):
    s = json.loads(Path(spec).read_text(encoding="utf8")); t = Path(out).with_suffix(".tmp.html").resolve(); t.write_text(page(s), encoding="utf8")
    async with async_playwright() as p:
        b = await p.chromium.launch(); g = await b.new_page(viewport={"width": 1080, "height": 1350})
        await g.goto(t.as_uri()); await g.evaluate("document.fonts.ready"); await g.wait_for_timeout(300)
        over = await g.evaluate("(()=>{const a=document.querySelector('.tx').getBoundingClientRect().bottom,l=document.querySelector('.sc')?600:1220;return a>l?Math.round(a-l):0})()")
        await g.screenshot(path=out, type="jpeg", quality=90); await b.close()
    t.unlink(); print(out, "text too long by %dpx" % over if over else "ok"); return over
if __name__ == "__main__": sys.exit(bool(asyncio.run(main(*sys.argv[1:3]))))
