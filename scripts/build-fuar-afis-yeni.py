#!/usr/bin/env python3
"""
Fuar afişi, yeni yerleşim: organizatör afişinin öğeleri aynı (başlık, alt başlık, tarih, İstanbul silüeti, WOW Hotel,
konum, B6–B7, ROCSHOMES) ama silüet küçültüldü; Tilda İnşaat + MİA Park Ocean logoları, site ve telefon büyüdü.

Yazılar yeniden dizildi (keskin); silüet, otel fotoğrafı ve ROCSHOMES logosu kaynak afişten kesildi
(sosyal-medya/fuar-afis/kaynak-afis.jpg, 1080×1350). Çıktı 1080×1350 ve 2160×2700.

    python3.13 scripts/build-fuar-afis-yeni.py
"""

import os
import subprocess
import tempfile

import numpy as np
from PIL import Image

KOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KOK)
OUT = os.path.join(ROOT, "sosyal-medya", "fuar-afis")
KAYNAK = os.path.join(OUT, "kaynak-afis.jpg")
K = 2
ALTIN = "#e2bd6e"
ALTIN_G = "linear-gradient(180deg,#fff6d2 0%,#f3d58e 30%,#d9ab55 58%,#b98a35 80%,#f0cf86 100%)"

SILUET = (0, 470, 1080, 890)          # kaynakta: eski tarih kutusunun alt yarısı + silüet + otel çerçevesinin üstü
OTEL = (682, 868, 1078, 1096)         # otel fotoğrafının çerçevesiz iç dikdörtgeni
ROCS = (143, 1090, 454, 1150)


def kes(g):
    im = Image.open(KAYNAK).convert("RGB")
    yol = {}
    yol["siluet"] = os.path.join(g, "siluet.png"); im.crop(SILUET).save(yol["siluet"])
    yol["otel"] = os.path.join(g, "otel.png"); im.crop(OTEL).save(yol["otel"])
    # ROCSHOMES: lacivert zeminden ayrılıp saydamlaştırılır
    r = np.asarray(im.crop(ROCS), np.float32)
    bg = np.median(np.concatenate([r[:3].reshape(-1, 3), r[-3:].reshape(-1, 3)]), axis=0)
    fark = np.clip((r - bg).max(axis=2), 0, None)
    a = np.clip((fark - 14) / 80, 0, 1)
    renk = np.clip((r - bg * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0, 255)
    rgba = np.dstack([renk, a * 255]).astype(np.uint8)
    yol["rocs"] = os.path.join(g, "rocs.png"); Image.fromarray(rgba, "RGBA").save(yol["rocs"])
    zemin = np.asarray(im.crop((60, 1300, 1020, 1345)), np.float32).reshape(-1, 3).mean(axis=0)
    tl = Image.open(os.path.join(ROOT, "public", "brand", "logo-tilda-beyaz.png")).convert("RGBA")
    tl = tl.crop(tl.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox())
    yol["tilda"] = os.path.join(g, "tilda.png"); tl.save(yol["tilda"])
    return yol, tl.width / tl.height, "#%02x%02x%02x" % tuple(int(v) for v in zemin)


TEL = ('<svg viewBox="0 0 24 24" style="width:{s}px;height:{s}px;flex:none" fill="none" stroke="{r}" stroke-width="2.2" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3'
       'a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>')
PIN = ('<svg viewBox="0 0 24 32" style="width:{w}px;height:{h}px;flex:none"><defs><linearGradient id="p" x1="0" y1="0" x2="0" y2="1">'
       '<stop offset="0" stop-color="#fbe3a2"/><stop offset=".55" stop-color="#d9ab55"/><stop offset="1" stop-color="#a77826"/></linearGradient></defs>'
       '<path d="M12 31s11-11.2 11-19A11 11 0 0 0 1 12c0 7.8 11 19 11 19z" fill="url(#p)"/><circle cx="12" cy="12" r="4.6" fill="#0d1d47"/></svg>')


def html(y, tilda_oran, zemin):
    f = lambda ad: "file://" + os.path.join(ROOT, "brand-source", "fonts", ad)
    mia = "file://" + os.path.join(ROOT, "public", "brand", "vektor", "mia-beyaz.svg")
    s = K
    px = lambda v: f"{v * s:.1f}px"
    # yerleşim (1080×1350 birimi)
    bant_y, bant_h = 266, 420
    mh = 178; mw = mh * 4764 / 3288                       # MİA logosu
    th = 54; tw = th * tilda_oran                          # Tilda logosu
    ara = 26
    sol_x, sol_w = 28, 584
    lx = sol_x + (sol_w - (tw + 2 * ara + 2 + mw)) / 2
    otel_x, otel_y, otel_w, otel_h = 636, 606, 410, 238
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Fr; src: url("{f('Fraunces-700.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: Ms; src: url("{f('Montserrat-var.ttf')}"); font-weight: 100 900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{px(1080)}; height:{px(1350)}; position:relative; overflow:hidden; font-family:Ms,sans-serif; color:#fff;
       background:radial-gradient(120% 70% at 50% 18%,#1a3170 0%,#10245a 38%,{zemin} 72%,#08132f 100%); }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.altin {{ background:{ALTIN_G}; -webkit-background-clip:text; background-clip:text; color:transparent; }}
.cizgi {{ height:{px(1.6)}; background:linear-gradient(90deg,rgba(226,189,110,0),{ALTIN} 50%,rgba(226,189,110,0)); }}
</style></head><body>
<!-- Başlık -->
<div class="a" style="left:0;top:{px(30)};width:{px(1080)};text-align:center">
  <div class="tek" style="font-family:Fr;font-weight:700;font-size:{px(60)};line-height:1.06;letter-spacing:-.005em">Gayrimenkul Dünyası</div>
  <div class="tek altin" style="font-family:Fr;font-weight:700;font-style:italic;font-size:{px(60)};line-height:1.14;transform:skewX(-8deg);display:inline-block">İstanbul'da Buluşuyor.</div>
  <div class="cizgi" style="margin:{px(12)} auto 0;width:{px(300)}"></div>
  <div style="margin-top:{px(12)};display:flex;align-items:center;justify-content:center;gap:{px(22)}">
    <span class="cizgi" style="width:{px(110)}"></span>
    <span class="tek" style="font-size:{px(26)};font-weight:500;line-height:1.25;letter-spacing:.01em">3. Global Lüks Gayrimenkul Projeleri ve Zirvesi</span>
    <span class="cizgi" style="width:{px(110)}"></span>
  </div>
</div>
<!-- İstanbul silüeti (küçültülmüş bant) -->
<img class="a" src="file://{y['siluet']}" style="left:0;top:{px(bant_y)};width:{px(1080)};height:{px(bant_h)};object-fit:cover;
     -webkit-mask-image:linear-gradient(180deg,transparent 0,#000 22%,#000 80%,transparent 100%);mask-image:linear-gradient(180deg,transparent 0,#000 22%,#000 80%,transparent 100%)">
<!-- Tarih -->
<div class="a" style="left:{px(212)};top:{px(bant_y - 14)};width:{px(656)};height:{px(268)};border-radius:{px(24)};
     background:linear-gradient(160deg,#13275f,#0b1a44);border:{px(2.4)} solid {ALTIN};
     box-shadow:0 0 {px(26)} rgba(226,189,110,.35),0 {px(14)} {px(40)} rgba(0,0,0,.45);display:flex;flex-direction:column;align-items:center;justify-content:center">
  <div class="tek altin" style="font-family:Fr;font-weight:700;font-size:{px(132)};line-height:.92">16–17</div>
  <div class="tek" style="margin-top:{px(8)};font-family:Fr;font-weight:700;font-size:{px(56)};letter-spacing:.12em;padding-left:.12em;line-height:1">
    ARALIK <span class="altin">2026</span></div>
</div>
<!-- Otel -->
<div class="a" style="left:{px(otel_x)};top:{px(otel_y)};width:{px(otel_w)};height:{px(otel_h)};border-radius:{px(26)};overflow:hidden;
     border:{px(3)} solid {ALTIN};box-shadow:0 {px(16)} {px(40)} rgba(0,0,0,.5)">
  <img src="file://{y['otel']}" style="width:100%;height:100%;object-fit:cover;object-position:50% 60%;display:block"></div>
<div class="a" style="left:{px(otel_x)};top:{px(otel_y + otel_h + 30)};width:{px(otel_w)};display:flex;align-items:center;gap:{px(16)}">
  {PIN.format(w=34 * s, h=45 * s)}
  <div style="font-size:{px(31)};font-weight:600;line-height:1.16">WOW Hotel İstanbul<br>Convention Center</div></div>
<div class="a" style="left:{px(otel_x)};top:{px(otel_y + otel_h + 140)};width:{px(otel_w)};height:{px(92)};border-radius:{px(18)};
     border:{px(2)} solid {ALTIN};background:rgba(226,189,110,.1);display:flex;align-items:center;justify-content:center;gap:{px(18)}">
  <span class="tek" style="font-size:{px(22)};font-weight:700;letter-spacing:.22em;color:{ALTIN}">STAND</span>
  <span class="tek" style="font-size:{px(48)};font-weight:800;letter-spacing:.02em">B6 – B7</span></div>
<!-- Katılımcı logoları -->
<div class="a" style="left:{px(sol_x)};top:{px(732)};width:{px(sol_w)};display:flex;justify-content:center">
  <img src="file://{y['rocs']}" style="height:{px(48)};display:block"></div>
<div class="a cizgi" style="left:{px(sol_x + 110)};top:{px(806)};width:{px(sol_w - 220)};opacity:.7"></div>
<div class="a" style="left:{px(lx)};top:{px(836)};height:{px(mh)};display:flex;align-items:center;gap:{px(ara)}">
  <img src="file://{y['tilda']}" style="height:{px(th)};display:block">
  <span style="width:{px(2)};height:{px(mh * .72)};background:linear-gradient(180deg,rgba(226,189,110,0),{ALTIN} 22%,{ALTIN} 78%,rgba(226,189,110,0))"></span>
  <img src="{mia}" style="height:{px(mh)};display:block"></div>
<div class="a tek" style="left:{px(sol_x)};top:{px(1050)};width:{px(sol_w)};text-align:center;font-size:{px(40)};font-weight:600;letter-spacing:.01em;line-height:1">miaparkocean.com</div>
<div class="a" style="left:{px(sol_x)};top:{px(1112)};width:{px(sol_w)};display:flex;align-items:center;justify-content:center;gap:{px(14)}">
  {TEL.format(s=48 * s, r=ALTIN)}<span class="tek altin" style="font-size:{px(68)};font-weight:800;letter-spacing:.03em;line-height:1">444 10 58</span></div>
<!-- Alt altın kavis -->
<svg class="a" style="left:0;top:{px(1206)};width:{px(1080)};height:{px(170)}" viewBox="0 0 1080 170" preserveAspectRatio="none">
  <defs><linearGradient id="k" x1="0" x2="1"><stop offset="0" stop-color="#e2bd6e" stop-opacity="0"/><stop offset=".25" stop-color="#e2bd6e"/>
  <stop offset=".75" stop-color="#f3d58e"/><stop offset="1" stop-color="#e2bd6e" stop-opacity="0"/></linearGradient></defs>
  <path d="M-20 150 C 260 40, 760 40, 1100 120" fill="none" stroke="url(#k)" stroke-width="3"/>
  <path d="M-20 168 C 300 70, 740 70, 1100 145" fill="none" stroke="url(#k)" stroke-width="1.4" opacity=".55"/>
</svg>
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
    g = tempfile.mkdtemp(prefix="afis2-")
    yol, oran, zemin = kes(g)
    h = os.path.join(g, "afis.html")
    open(h, "w", encoding="utf-8").write(html(yol, oran, zemin))
    js = os.path.join(g, "r.cjs"); open(js, "w").write(JS)
    png = os.path.join(g, "afis.png")
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, h, png, str(1080 * K), str(1350 * K)], check=True, env={**os.environ, "NODE_PATH": npm})
    son = Image.open(png).convert("RGB")
    son.save(os.path.join(OUT, "mia-fuar-afis-yeni-2160x2700.jpg"), quality=95, subsampling=0)
    son.resize((1080, 1350), Image.LANCZOS).save(os.path.join(OUT, "mia-fuar-afis-yeni-1080x1350.jpg"), quality=93)
    print("  → sosyal-medya/fuar-afis/mia-fuar-afis-yeni-1080x1350.jpg, -2160x2700.jpg")


if __name__ == "__main__":
    main()
