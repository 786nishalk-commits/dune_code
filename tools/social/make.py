"""Makes a branded 1080x1350 social picture.
python3 tools/social/make.py spec.json out.jpg
spec: {"style":"photo|screen|list","lang":"en|ar","title":"...","text":"...","image":"samples/img/loaded.webp","items":["..."]}
"idea" style: one short title and one big visual, no small text. {"style":"idea","title":"...","scene":"chat|files|compare|notice|facts","tone":"ink|light|cyan", ...}
  chat: "time", "ask", "answer" | files: "items" | compare: "left":["12","label"], "right":["9","label"] | notice: "from","line","buttons":[2] | facts: "head","items","mark":"no|yes"
"full" style (preferred): a real photo fills the whole picture with one short line on it. {"style":"full","title":"Line one.\nLine two.","image":"...","tone":"dark|light","pos":"top|bottom","focus":"50% 50%","zoom":1,"down":0,"size":118}  (down moves the photo lower to clear the title)
"hero" style (approved by the owner, 1 January 2027): a studio scene with a clear service message above it. {"style":"hero","label":"ERP software, Qatar","title":"Line one\nline two.","text":"One short line.","image":"../tools/social/scenes/laptop.jpg","tone":"dark|light"}
  tone is the background: dark = white words.
image is a path inside website/. Needs playwright with chromium."""
import sys, json, html, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
W = Path(__file__).resolve().parents[2] / "website"
def idea(s):
    e = html.escape; ar = s.get("lang") == "ar"; c = s["scene"]
    bg, fg, mute, card = {"ink": ("#0D1422", "#fff", "#8FA3B8", "#1B2740"), "light": ("#F7F9FB", "#0D1422", "#55657A", "#fff"), "cyan": ("#41DDCF", "#0D1422", "#0D1422", "#fff")}[s.get("tone", "light")]
    if c == "chat": v = f'<div class="tm">{e(s["time"])}</div><div class="bb q">{e(s["ask"])}</div><div class="bb a">{e(s["answer"])}</div>'
    elif c == "files": v = "".join(f'<div class="fl" style="margin-inline-start:{i*56}px"><svg width="58" height="72" viewBox="0 0 58 72"><path d="M6 0h32l20 20v46a6 6 0 0 1-6 6H6a6 6 0 0 1-6-6V6a6 6 0 0 1 6-6z" fill="#14A396"/><path d="M38 0l20 20H44a6 6 0 0 1-6-6z" fill="#0D1422" opacity=".35"/><path d="M12 34h34M12 46h34M12 58h34M29 34v24" stroke="#fff" stroke-width="3"/></svg><span dir="ltr">{e(n)}</span></div>' for i, n in enumerate(s["items"]))
    elif c == "compare": v = '<div class="cp">' + "".join(f'<div class="{k}"><b>{e(s[k][0])}</b><span>{e(s[k][1])}</span></div>' for k in ("left", "right")) + "</div>"
    elif c == "notice": v = f'<div class="nt"><small>{e(s["from"])}</small><b>{e(s["line"])}</b><div><i>{e(s["buttons"][0])}</i><i>{e(s["buttons"][1])}</i></div></div>'
    else: v = f'<div class="fc"><h2>{e(s["head"])}</h2>' + "".join(f'<div><span>{e(i)}</span><u class="{s.get("mark","no")}">{"✓" if s.get("mark") == "yes" else "✕"}</u></div>' for i in s["items"]) + "</div>"
    return f'''<!DOCTYPE html><html lang="{"ar" if ar else "en"}" dir="{"rtl" if ar else "ltr"}"><meta charset="utf-8"><link rel="stylesheet" href="{(W/"fonts/fonts.css").as_uri()}"><style>
*{{box-sizing:border-box;margin:0}}html,body{{width:1080px;height:1350px;overflow:hidden}}body{{position:relative;font-family:Inter;background:{bg};color:{fg}}}
.tx{{position:absolute;inset:88px 80px auto}}h1{{font:700 124px/{1.25 if ar else 1} "Space Grotesk";letter-spacing:{0 if ar else "-.045em"};text-wrap:balance}}
.vs{{position:absolute;inset:500px 80px 170px;display:flex;flex-direction:column;justify-content:center}}
.tm{{font-size:38px;font-weight:500;color:{mute};text-align:center;margin-bottom:38px}}.bb{{font-size:54px;line-height:1.25;font-weight:500;padding:36px 46px;border-radius:48px;max-width:790px;text-wrap:balance}}.q{{background:{card};align-self:flex-start;border-end-start-radius:10px}}.a{{background:#41DDCF;color:#0D1422;font-weight:600;align-self:flex-end;border-end-end-radius:10px;margin-top:30px}}
.fl{{display:flex;align-items:center;gap:34px;background:{card};border:2px solid #E2E8EF;border-radius:26px;padding:36px 42px;font-size:46px;font-weight:600;margin-bottom:26px;width:752px;letter-spacing:-.02em;white-space:nowrap}}
.cp{{display:grid;grid-template-columns:1fr 1fr;gap:28px}}.cp>div{{border-radius:44px;height:540px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:26px}}.cp b{{font:700 300px/.85 "Space Grotesk";letter-spacing:-.06em}}.cp span{{font-size:42px;font-weight:600}}.left{{background:#fff}}.right{{background:#0D1422;color:#fff}}
.nt{{background:{card};color:{fg};border-radius:48px;padding:54px;box-shadow:0 40px 90px -40px rgba(13,20,34,.4)}}.nt small{{font-size:38px;font-weight:500;color:{mute}}}.nt b{{display:block;font:700 86px/1.1 "Space Grotesk";letter-spacing:-.04em;margin:20px 0 48px}}.nt div{{display:grid;grid-template-columns:1fr 1fr;gap:22px}}.nt i{{font-style:normal;font-size:42px;font-weight:600;text-align:center;padding:32px 0;border-radius:99px;background:#E8EEF4}}.nt i:first-child{{background:#41DDCF;color:#0D1422}}
.fc{{background:{card};border-radius:48px;padding:44px 54px 26px;box-shadow:0 40px 90px -40px rgba(13,20,34,.4)}}.fc h2{{font-size:38px;font-weight:500;color:{mute};padding-bottom:22px}}.fc>div{{display:flex;justify-content:space-between;align-items:center;font-size:54px;font-weight:600;padding:30px 0;border-top:2px solid {"#2C3A55" if s.get("tone")=="ink" else "#E2E8EF"}}}.fc u{{text-decoration:none;width:70px;height:70px;border-radius:50%;display:grid;place-items:center;font-size:36px;color:#fff;background:#D9444B}}.fc u.yes{{background:#14A396}}
footer{{position:absolute;inset:auto 80px 62px;display:flex;align-items:center;justify-content:space-between;direction:ltr}}.wm{{display:flex;align-items:center;font:800 44px/1 Manrope;letter-spacing:-.05em}}.wm img{{width:62px;height:62px;margin-right:16px;border-radius:14px}}.ct{{font-size:32px;font-weight:600}}
</style><body><div class="tx"><h1>{e(s["title"])}</h1></div><div class="vs">{v}</div><footer><div class="wm"><img src="{(W/"icon.svg").as_uri()}">dunecode</div><div class="ct">dunecode.qa</div></footer></body></html>'''
def full(s):
    e = html.escape; ar = s.get("lang") == "ar"; dark = s.get("tone", "dark") == "dark"; top = s.get("pos", "top") == "top"; c = "13,20,34" if dark else "255,255,255"
    return f'''<!DOCTYPE html><html lang="{"ar" if ar else "en"}" dir="{"rtl" if ar else "ltr"}"><meta charset="utf-8"><link rel="stylesheet" href="{(W/"fonts/fonts.css").as_uri()}"><style>
*{{box-sizing:border-box;margin:0}}html,body{{width:1080px;height:1350px;overflow:hidden}}body{{position:relative;font-family:Inter;color:{"#fff" if dark else "#0D1422"};background:{"#0D1422" if dark else "#F3F4F4"}}}
.im{{position:absolute;inset:0;background:url({(W/s["image"]).as_uri()}) {s.get("focus","50% 50%")}/cover;transform:translateY({s.get("down",0)}px) scale({s.get("zoom",1)});{"-webkit-mask-image:linear-gradient(180deg,transparent,#000 150px);" if s.get("down") else ""}}}
.sh{{position:absolute;inset:0;background:linear-gradient({"180deg" if top else "0deg"},rgba({c},.78),rgba({c},.45) 24%,rgba({c},0) 48%),linear-gradient(0deg,rgba({c},.8),rgba({c},0) 17%)}}
.tx{{position:absolute;inset:{"84px 76px auto" if top else "auto 76px 200px"}}}h1{{font:700 {s.get("size",118)}px/{1.25 if ar else 1.02} "Space Grotesk";letter-spacing:{0 if ar else "-.045em"};white-space:pre-line}}
footer{{position:absolute;inset:auto 76px 60px;display:flex;align-items:center;justify-content:space-between;direction:ltr}}.wm{{display:flex;align-items:center;font:800 44px/1 Manrope;letter-spacing:-.05em}}.wm img{{width:60px;height:60px;margin-right:16px;border-radius:14px}}.ct{{font-size:32px;font-weight:600}}
</style><body><div class="im"></div><div class="sh"></div><div class="tx"><h1>{e(s["title"])}</h1></div><footer><div class="wm"><img src="{(W/"icon.svg").as_uri()}">dunecode</div><div class="ct">dunecode.qa</div></footer></body></html>'''
def hero(s):
    e = html.escape; ar = s.get("lang") == "ar"; dark = s.get("tone") == "dark"; fg = "#fff" if dark else "#0D1422"
    return f'''<!DOCTYPE html><html lang="{"ar" if ar else "en"}" dir="{"rtl" if ar else "ltr"}"><meta charset="utf-8"><link rel="stylesheet" href="{(W/"fonts/fonts.css").as_uri()}"><style>
*{{box-sizing:border-box;margin:0}}html,body{{width:1080px;height:1350px;overflow:hidden}}body{{position:relative;font-family:Inter;color:{fg};background:url({(W/s["image"]).as_uri()}) 50% 50%/cover}}
.hd{{position:absolute;inset:72px 72px auto;display:flex;align-items:center;font-size:34px;font-weight:500;direction:ltr}}.hd b{{font:800 38px/1 Manrope;letter-spacing:-.02em}}.hd b i{{font-style:normal;color:{"#41DDCF" if dark else s.get("accent","#fff")}}}.hd u{{width:2px;height:32px;background:currentColor;margin:0 21px 0 23px}}.hd em{{margin-left:auto;font-style:normal}}
.tx{{position:absolute;inset:{s.get("top",146)}px 72px auto}}h1{{font:700 {s.get("size",90)}px/{1.3 if ar else 1.04} Manrope;letter-spacing:{0 if ar else "-.04em"};white-space:pre-line}}p{{font-size:40px;font-weight:500;margin-top:20px}}
</style><body><div class="hd"><b>dune<i>code</i></b><u></u>{e(s["label"])}<em>dunecode.qa</em></div><div class="tx"><h1>{e(s["title"])}</h1><p>{e(s.get("text",""))}</p></div></body></html>'''
def page(s):
    if s["style"] == "hero": return hero(s)
    if s["style"] == "full": return full(s)
    if s["style"] == "idea": return idea(s)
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
        over = await g.evaluate("(()=>{const a=document.querySelector('.tx').getBoundingClientRect().bottom,v=document.querySelector('.vs'),l=v?Math.min(...[...v.children].map(x=>x.getBoundingClientRect().top))-30:document.querySelector('.sc')?600:1220;return a>l?Math.round(a-l):0})()")
        await g.screenshot(path=out, type="jpeg", quality=90); await b.close()
    t.unlink(); print(out, "text too long by %dpx" % over if over else "ok"); return over
if __name__ == "__main__": sys.exit(bool(asyncio.run(main(*sys.argv[1:3]))))
