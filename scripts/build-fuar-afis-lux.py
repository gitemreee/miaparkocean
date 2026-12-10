#!/usr/bin/env python3
"""
Fuar afişi, lüks davetiye dili: projenin alacakaranlık fotoğrafı tam sayfa, ince altın çerçeve, zarif serif yazılar.

Bilgiler: 3. Global Lüks Gayrimenkul Projeleri ve Zirvesi · 16–17 Aralık 2026 · WOW Hotel İstanbul Convention Center ·
Stand B2 · Tilda İnşaat + MİA Park Ocean · miaparkocean.com · 444 10 58.
Ana görsel: film-source/higgsfield-kare/06-aksam.jpg. Çıktı 1080×1350 ve 2160×2700.

    python3.13 scripts/build-fuar-afis-lux.py
"""

import os
import subprocess
import tempfile

from PIL import Image, ImageEnhance

KOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KOK)
OUT = os.path.join(ROOT, "sosyal-medya", "fuar-afis")
K = 2
ALTIN = "#d8b46a"
ALTIN_G = "linear-gradient(180deg,#fff4d0 0%,#f0d08a 28%,#cfa04c 55%,#a87a2a 78%,#e9c77d 100%)"
GORSEL = os.path.join(ROOT, "film-source", "higgsfield-kare", "06-aksam.jpg")


def hazirla(g):
    im = Image.open(GORSEL).convert("RGB")
    w = im.width
    h = round(w * 1350 / 1080)
    y0 = 520                                               # binalar üst-ortada kalsın; alt bölge logolara temiz zemin
    im = im.crop((0, y0, w, y0 + h))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    yol = os.path.join(g, "gorsel.jpg"); im.save(yol, quality=95)
    tl = Image.open(os.path.join(ROOT, "public", "brand", "logo-tilda-beyaz.png")).convert("RGBA")
    tl = tl.crop(tl.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox())
    tyol = os.path.join(g, "tilda.png"); tl.save(tyol)
    return yol, tyol, tl.width / tl.height


TEL = ('<svg viewBox="0 0 24 24" style="width:{s}px;height:{s}px;flex:none" fill="none" stroke="{r}" stroke-width="1.7" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3'
       'a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>')


def html(gorsel, tilda, oran):
    f = lambda ad: "file://" + os.path.join(ROOT, "brand-source", "fonts", ad)
    mia = "file://" + os.path.join(ROOT, "public", "brand", "vektor", "mia-beyaz.svg")
    s = K
    px = lambda v: f"{v * s:.2f}px"
    mh = 124; mw = mh * 4764 / 3288
    th = 40; tw = th * oran
    ara = 30
    cer = 28                                               # çerçeve iç payı
    elmas = lambda x, y, r: (f'<div class="a" style="left:{px(x - r)};top:{px(y - r)};width:{px(2 * r)};height:{px(2 * r)};'
                             f'transform:rotate(45deg);border:{px(1.2)} solid {ALTIN};background:#0a1430"></div>')
    hat = lambda x, y, w: (f'<div class="a" style="left:{px(x)};top:{px(y)};width:{px(w)};height:{px(1)};'
                           f'background:linear-gradient(90deg,rgba(216,180,106,0),{ALTIN} 50%,rgba(216,180,106,0))"></div>')
    kose = lambda x, y, sx, sy: (f'<svg class="a" style="left:{px(x)};top:{px(y)};width:{px(46)};height:{px(46)};transform:scale({sx},{sy})" viewBox="0 0 46 46">'
                                 f'<path d="M1 44 V12 Q1 1 12 1 H44" fill="none" stroke="{ALTIN}" stroke-width="1.6"/>'
                                 f'<path d="M7 44 V15 Q7 7 15 7 H44" fill="none" stroke="{ALTIN}" stroke-width=".8" opacity=".7"/></svg>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Co; src: url("{f('Cormorant-var.ttf')}"); font-weight: 300 700; }}
@font-face {{ font-family: Ms; src: url("{f('Montserrat-var.ttf')}"); font-weight: 100 900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{px(1080)}; height:{px(1350)}; position:relative; overflow:hidden; font-family:Ms,sans-serif; color:#fff; background:#070d22; font-variant-numeric:lining-nums; font-feature-settings:'lnum' 1; }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.altin {{ background:{ALTIN_G}; -webkit-background-clip:text; background-clip:text; color:transparent; }}
.caps {{ text-transform:uppercase; }}
</style></head><body>
<img class="a" src="file://{gorsel}" style="left:0;top:0;width:{px(1080)};height:{px(1350)};object-fit:cover">
<!-- okunurluk için koyu geçişler -->
<div class="a" style="left:0;top:0;width:100%;height:100%;background:
   linear-gradient(180deg,rgba(5,10,30,.7) 0%,rgba(5,10,30,.34) 20%,rgba(5,10,30,0) 38%,rgba(5,10,30,0) 63%,rgba(5,10,30,.72) 70.5%,rgba(5,10,30,.95) 75%,#050a1e 79%,#050a1e 100%)"></div>
<div class="a" style="left:0;top:0;width:100%;height:100%;background:radial-gradient(120% 90% at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.45) 100%)"></div>
<!-- altın çerçeve -->
<div class="a" style="left:{px(cer)};top:{px(cer)};width:{px(1080 - 2 * cer)};height:{px(1350 - 2 * cer)};border:{px(1)} solid rgba(216,180,106,.55)"></div>
{kose(cer - 8, cer - 8, 1, 1)}{kose(1080 - cer - 38, cer - 8, -1, 1)}{kose(cer - 8, 1350 - cer - 38, 1, -1)}{kose(1080 - cer - 38, 1350 - cer - 38, -1, -1)}

<!-- üst: etkinlik -->
<div class="a tek caps" style="left:0;top:{px(78)};width:{px(1080)};text-align:center;font-size:{px(17)};font-weight:500;letter-spacing:.34em;padding-left:.34em;color:{ALTIN}">
  3. Global Lüks Gayrimenkul Projeleri ve Zirvesi</div>
{hat(250, 120, 270)}{hat(560, 120, 270)}{elmas(540, 120.5, 5)}
<div class="a" style="left:0;top:{px(140)};width:{px(1080)};text-align:center">
  <div class="tek" style="font-family:Co;font-weight:500;font-size:{px(66)};line-height:1.04;letter-spacing:.01em">Gayrimenkul Dünyası</div>
  <div class="tek altin" style="font-family:Co;font-weight:600;font-style:italic;font-size:{px(70)};line-height:1.08;transform:skewX(-10deg);display:inline-block;padding:0 {px(12)}">İstanbul'da Buluşuyor</div>
</div>
<!-- tarih -->
<div class="a" style="left:0;top:{px(318)};width:{px(1080)};text-align:center">
  <div class="tek altin" style="font-family:Co;font-weight:400;font-size:{px(190)};line-height:.86;letter-spacing:-.01em">16–17</div>
  <div class="tek caps" style="margin-top:{px(14)};font-size:{px(26)};font-weight:400;letter-spacing:.62em;padding-left:.62em">Aralık 2026</div>
</div>

<!-- alt: logolar -->
<div class="a tek caps" style="left:0;top:{px(965)};width:{px(1080)};display:flex;align-items:center;justify-content:center;gap:{px(18)};
     font-size:{px(15)};font-weight:500;letter-spacing:.42em;color:{ALTIN}">
  <span style="width:{px(70)};height:1px;background:linear-gradient(90deg,rgba(216,180,106,0),{ALTIN})"></span><span style="padding-left:.42em">Standımızda sizi bekliyoruz</span>
  <span style="width:{px(70)};height:1px;background:linear-gradient(90deg,{ALTIN},rgba(216,180,106,0))"></span></div>
<div class="a" style="left:{px(540 - (tw + 2 * ara + 1 + mw) / 2)};top:{px(1000)};height:{px(mh)};display:flex;align-items:center;gap:{px(ara)}">
  <img src="file://{tilda}" style="height:{px(th)};display:block">
  <span style="width:1px;height:{px(mh * .7)};background:linear-gradient(180deg,rgba(216,180,106,0),{ALTIN} 25%,{ALTIN} 75%,rgba(216,180,106,0))"></span>
  <img src="{mia}" style="height:{px(mh)};display:block"></div>

<!-- alt: bilgi şeridi (mekân · stand · iletişim) -->
<div class="a" style="left:{px(64)};top:{px(1160)};width:{px(952)};height:{px(120)};display:grid;grid-template-columns:1fr {px(230)} 1fr;align-items:center">
  <div style="text-align:center">
    <div class="tek caps" style="font-size:{px(13)};font-weight:600;letter-spacing:.34em;padding-left:.34em;color:{ALTIN}">Konum</div>
    <div class="tek" style="margin-top:{px(8)};font-family:Co;font-weight:600;font-size:{px(30)};line-height:1.08">WOW Hotel İstanbul</div>
    <div class="tek" style="font-size:{px(15)};font-weight:400;letter-spacing:.12em;opacity:.85">Convention Center</div></div>
  <div style="height:{px(120)};border-left:1px solid rgba(216,180,106,.6);border-right:1px solid rgba(216,180,106,.6);text-align:center;display:flex;flex-direction:column;justify-content:center">
    <div class="tek caps" style="font-size:{px(13)};font-weight:600;letter-spacing:.34em;padding-left:.34em;color:{ALTIN}">Stand</div>
    <div class="tek altin" style="font-family:Co;font-weight:600;font-size:{px(86)};line-height:.9">B2</div></div>
  <div style="text-align:center">
    <div class="tek caps" style="font-size:{px(13)};font-weight:600;letter-spacing:.34em;padding-left:.34em;color:{ALTIN}">Bilgi ve Randevu</div>
    <div class="tek" style="margin-top:{px(6)};display:flex;align-items:center;justify-content:center;gap:{px(10)}">{TEL.format(s=24 * s, r=ALTIN)}
      <span style="font-family:Co;font-weight:600;font-size:{px(38)};line-height:1">444 10 58</span></div>
    <div class="tek" style="margin-top:{px(4)};font-size:{px(15)};font-weight:400;letter-spacing:.12em;opacity:.85">miaparkocean.com</div></div>
</div>
</body></html>"""


JS = r"""
const { chromium } = require("playwright");
(async () => {
  const [html, png, w, h] = process.argv.slice(2);
  const t = await chromium.launch();
  const s = await t.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await s.goto("file://" + html);
  await s.evaluate(() => document.fonts.ready);
  await s.waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth > 0));
  await s.screenshot({ path: png });
  await t.close();
})();
"""


def main():
    g = tempfile.mkdtemp(prefix="afis-lux-")
    gorsel, tilda, oran = hazirla(g)
    h = os.path.join(g, "afis.html")
    open(h, "w", encoding="utf-8").write(html(gorsel, tilda, oran))
    js = os.path.join(g, "r.cjs"); open(js, "w").write(JS)
    png = os.path.join(g, "afis.png")
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, h, png, str(1080 * K), str(1350 * K)], check=True, env={**os.environ, "NODE_PATH": npm})
    son = Image.open(png).convert("RGB")
    son.save(os.path.join(OUT, "mia-fuar-afis-lux-2160x2700.jpg"), quality=95, subsampling=0)
    son.resize((1080, 1350), Image.LANCZOS).save(os.path.join(OUT, "mia-fuar-afis-lux-1080x1350.jpg"), quality=93)
    print("  → sosyal-medya/fuar-afis/mia-fuar-afis-lux-1080x1350.jpg, -2160x2700.jpg")


if __name__ == "__main__":
    main()
