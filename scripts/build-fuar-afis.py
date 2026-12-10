#!/usr/bin/env python3
"""
Fuar afişi (3. Global Lüks Gayrimenkul Projeleri ve Zirvesi, 16–17 Aralık 2026, WOW Hotel İstanbul, B6–B7):
organizatörün afişinde sol alttaki Çağdaş Invest logosunun yerine Tilda İnşaat + MİA Park Ocean logoları,
altında miaparkocean.com ve 444 10 58.

Kaynak: sosyal-medya/fuar-afis/kaynak-afis.jpg (1080×1350). Çıktı 2× (2160×2700): zemin büyütülür,
logolar ve yazılar vektör/yüksek çözünürlükten keskin basılır.

    python3.13 scripts/build-fuar-afis.py
"""

import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageFilter

KOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KOK)
OUT = os.path.join(ROOT, "sosyal-medya", "fuar-afis")
KAYNAK = os.path.join(OUT, "kaynak-afis.jpg")
K = 2                                                      # çıktı ölçeği
SIL = (140, 1152, 452, 1292)                               # Çağdaş Invest'in kapladığı alan (kaynakta, px)
ORTA_X = 298                                               # ROCSHOMES logosunun ortası; yeni blok da buna hizalı
ALTIN = "#e2bd6e"                                          # afişteki altın yazılarla uyumlu


def temizle(im):
    """Silinecek alanı üst ve alt kenarındaki zemin renginden dikey geçişle doldurur, hafif kumlama ekler."""
    a = np.asarray(im, np.float32).copy()
    x0, y0, x1, y1 = SIL
    ust = a[y0 - 4:y0, x0:x1].mean(axis=0)
    alt = a[y1:y1 + 4, x0:x1].mean(axis=0)
    t = np.linspace(0, 1, y1 - y0)[:, None, None]
    dolgu = ust[None] * (1 - t) + alt[None] * t
    dolgu += np.random.default_rng(7).normal(0, 1.3, dolgu.shape)
    # kenarlarda 8 px yumuşak geçiş
    m = np.ones((y1 - y0, x1 - x0), np.float32)
    for i in range(8):
        f = (i + 1) / 9
        m[:, i] = np.minimum(m[:, i], f); m[:, -1 - i] = np.minimum(m[:, -1 - i], f)
    m = m[..., None]
    a[y0:y1, x0:x1] = dolgu * m + a[y0:y1, x0:x1] * (1 - m)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def tilda_png(yol):
    lg = Image.open(os.path.join(ROOT, "public", "brand", "logo-tilda-beyaz.png")).convert("RGBA")
    lg.crop(lg.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()).save(yol)
    return lg.width / lg.height


TEL = ('<svg viewBox="0 0 24 24" style="width:{s}px;height:{s}px;flex:none" fill="none" stroke="{r}" stroke-width="2.2" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3'
       'a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>')


def html(zemin, tilda, tilda_oran):
    f = lambda ad: "file://" + os.path.join(ROOT, "brand-source", "fonts", ad)
    mia = "file://" + os.path.join(ROOT, "public", "brand", "vektor", "mia-beyaz.svg")
    mh = 80                                                # MİA logosu yüksekliği (kaynak px)
    mw = mh * 4764 / 3288
    th = 38
    tw = th * tilda_oran
    ara = 26
    blok_w = tw + ara * 2 + 1.5 + mw
    x = ORTA_X - blok_w / 2
    y = 1160
    s = K
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Ms; src: url("{f('Montserrat-var.ttf')}"); font-weight: 100 900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{1080 * s}px; height:{1350 * s}px; position:relative; overflow:hidden; font-family:Ms,sans-serif; }}
.a {{ position:absolute; }}
</style></head><body>
<img class="a" src="file://{zemin}" style="left:0;top:0;width:{1080 * s}px;height:{1350 * s}px">
<div class="a" style="left:{x * s:.1f}px;top:{y * s}px;height:{mh * s}px;display:flex;align-items:center;gap:{ara * s}px">
  <img src="file://{tilda}" style="height:{th * s}px;display:block">
  <span style="width:{1.5 * s}px;height:{mh * .78 * s}px;background:linear-gradient(180deg,rgba(226,189,110,0),{ALTIN} 22%,{ALTIN} 78%,rgba(226,189,110,0))"></span>
  <img src="{mia}" style="height:{mh * s}px;display:block">
</div>
<div class="a" style="left:{(ORTA_X - 200) * s}px;top:{(y + mh + 12) * s}px;width:{400 * s}px;text-align:center;color:#fff;
     font-size:{23 * s}px;font-weight:600;letter-spacing:.02em;line-height:1">miaparkocean.com</div>
<div class="a" style="left:{(ORTA_X - 200) * s}px;top:{(y + mh + 46) * s}px;width:{400 * s}px;display:flex;align-items:center;justify-content:center;gap:{9 * s}px;
     color:{ALTIN};font-size:{30 * s}px;font-weight:700;letter-spacing:.03em;line-height:1">{TEL.format(s=25 * s, r=ALTIN)}444 10 58</div>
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
    g = tempfile.mkdtemp(prefix="afis-")
    im = temizle(Image.open(KAYNAK).convert("RGB"))
    zemin = os.path.join(g, "zemin.png")
    im.resize((1080 * K, 1350 * K), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 35, 2)).save(zemin)
    tilda = os.path.join(g, "tilda.png")
    oran = tilda_png(tilda)
    h = os.path.join(g, "afis.html")
    open(h, "w", encoding="utf-8").write(html(zemin, tilda, oran))
    js = os.path.join(g, "r.cjs")
    open(js, "w").write(JS)
    png = os.path.join(g, "afis.png")
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, h, png, str(1080 * K), str(1350 * K)], check=True, env={**os.environ, "NODE_PATH": npm})
    son = Image.open(png).convert("RGB")
    son.save(os.path.join(OUT, "mia-fuar-afis-2160x2700.jpg"), quality=95, subsampling=0)
    son.resize((1080, 1350), Image.LANCZOS).save(os.path.join(OUT, "mia-fuar-afis-1080x1350.jpg"), quality=93)
    for ad in ("mia-fuar-afis-2160x2700.jpg", "mia-fuar-afis-1080x1350.jpg"):
        print("  →", os.path.relpath(os.path.join(OUT, ad), ROOT))


if __name__ == "__main__":
    main()
