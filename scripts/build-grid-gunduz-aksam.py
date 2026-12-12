#!/usr/bin/env python3
"""
Instagram 3'lü grid — GÜNDÜZ BAŞKA, GECE BAŞKA (fiyatsız). Projenin dış görünümü soldan sağa gündüzden geceye geçer.
Zemin: gündüz panoraması (panorama-7k.jpg) gece panoramasının (gece-genis-ham.png) koordinatına hizalanıp
maskeyle harmanlanır: gökyüzü geniş bir geçişle, zemin ise iyi hizalanan sol ön blok üzerinde döner.
Gönderiler 3:4 (1080×1440). Paylaşım sırası: önce SAĞ (1), sonra ORTA (2), en son SOL (3).

    python3.13 scripts/build-grid-gunduz-aksam.py
"""

import importlib.util
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image

KOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KOK)
OUT = os.path.join(ROOT, "sosyal-medya", "grid-gunduz-aksam")
K = 2
W, H, P = 3240, 1440, 1080
DERIN, BUZ = "#04283a", "#ddf7fa"

_s = importlib.util.spec_from_file_location("fk", os.path.join(KOK, "build-fiyat-kartlari.py"))
fk = importlib.util.module_from_spec(_s); _s.loader.exec_module(fk)
JS, TEL = fk.JS, fk.TEL

# Hizalama (kenar korelasyonuyla bulundu): gece 1600 px genişliğe indirildiğinde gündüz 1600*1.3675 px genişlikte,
# (295, 204) ofsetinde örtüşür.
HIZA = (1.3675, 295, 204)


def zemin(g):
    gun = Image.open(os.path.join(ROOT, "baski", "brosur-60x26", "kaynak", "panorama-7k.jpg")).convert("RGB")
    gec = Image.open(os.path.join(ROOT, "signage-source", "hf-bilbord8", "gece-genis-ham.png")).convert("RGB")
    gw, gh = gec.size
    f = gw / 1600
    s, ox, oy = HIZA
    OW, OH = W * K, H * K
    cw = round(gh * W / H); x0 = (gw - cw) // 2
    gece = gec.crop((x0, 0, x0 + cw, gh)).resize((OW, OH), Image.LANCZOS)
    k = 1600 * s * f / gun.size[0]
    L, T = (ox * f + x0) / k, oy * f / k
    gunduz = gun.resize((OW, OH), Image.LANCZOS, box=(L, T, L + cw / k, T + gh / k))
    xs = np.linspace(0, 1, OW)[None, :]; ys = np.linspace(0, 1, OH)[:, None]

    def ss(a, b, x):
        t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    v = ss(.11, .185, ys)                                  # ufkun altı: zemin maskesi
    m = ss(.22, .82, xs) * (1 - v) + ss(.15, .285, xs) * v
    o = np.asarray(gunduz, np.float32) * (1 - m[..., None]) + np.asarray(gece, np.float32) * m[..., None]
    yol = os.path.join(g, "zemin.jpg")
    Image.fromarray(o.clip(0, 255).astype("uint8")).save(yol, quality=93)
    return yol


def html(zem):
    f = lambda ad: "file://" + os.path.join(ROOT, "brand-source", "fonts", ad)
    logo = "file://" + os.path.join(ROOT, "public", "brand", "vektor", "mia-beyaz.svg")
    px = lambda v: f"{v * K:.2f}px"
    gunes = (f'<svg viewBox="0 0 24 24" style="width:{px(26)};height:{px(26)}" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round">'
             f'<circle cx="12" cy="12" r="4.2"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg>')
    batim = (f'<svg viewBox="0 0 24 24" style="width:{px(26)};height:{px(26)}" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round">'
             f'<path d="M5 16a7 7 0 0 1 14 0M2 16h20M5 20h14M12 4v3M4.2 8.2l1.8 1.8M19.8 8.2 18 10"/></svg>')
    ay = (f'<svg viewBox="0 0 24 24" style="width:{px(24)};height:{px(24)}" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round">'
          f'<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>')

    def cip(i, ikon, metin):
        return (f'<div class="a cam tek" style="left:{px(i * P + P / 2 - 150)};top:{px(1296)};width:{px(300)};height:{px(66)};border-radius:99px;'
                f'display:flex;align-items:center;justify-content:center;gap:{px(12)};font-size:{px(22)};font-weight:800;letter-spacing:.22em">{ikon}{metin}</div>')

    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Fr; src: url("{f('Fraunces-700.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-600.ttf')}"); font-weight: 600; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-700.ttf')}"); font-weight: 700 800; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{px(W)}; height:{px(H)}; position:relative; overflow:hidden; font-family:Mn,sans-serif; color:#fff; background:{DERIN}; }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.golge {{ text-shadow:0 {px(2)} {px(18)} rgba(2,24,36,.6),0 0 {px(4)} rgba(2,24,36,.35); }}
.cam {{ background:linear-gradient(160deg,rgba(255,255,255,.26),rgba(255,255,255,.08)),rgba(4,40,58,.28);
        -webkit-backdrop-filter:blur({px(14)}) saturate(.8); backdrop-filter:blur({px(14)}) saturate(.8);
        border:{px(1.5)} solid rgba(255,255,255,.5); box-shadow:0 {px(14)} {px(36)} rgba(0,0,0,.3); }}
</style></head><body>
<img class="a" src="file://{zem}" style="left:0;top:0;width:{px(W)};height:{px(H)}">
<div class="a" style="left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,rgba(4,40,58,.42) 0%,rgba(4,40,58,.12) 15%,rgba(4,40,58,0) 24%,
     rgba(4,40,58,0) 80%,rgba(4,40,58,.4) 100%)"></div>

<!-- 1: gündüz -->
<div class="a" style="left:{px(70)};top:{px(50)}">
  <div class="tek golge" style="font-size:{px(21)};font-weight:800;letter-spacing:.3em">İZMİT · MİA BÖLGESİ</div>
  <div class="tek golge" style="margin-top:{px(8)};font-family:Fr;font-weight:700;font-size:{px(112)};line-height:1">Gündüz başka,</div>
</div>
<!-- 2: logo -->
<img class="a" src="{logo}" style="left:{px(P + P / 2 - 105)};top:{px(36)};width:{px(210)};filter:drop-shadow(0 {px(4)} {px(16)} rgba(2,24,36,.55))">
<!-- 3: gece -->
<div class="a" style="right:{px(70)};top:{px(50)};text-align:right">
  <div class="tek golge" style="font-size:{px(21)};font-weight:800;letter-spacing:.3em;color:#ffe3ad">ÖZEL GECE AYDINLATMASI</div>
  <div class="tek golge" style="margin-top:{px(8)};font-family:Fr;font-weight:700;font-size:{px(112)};line-height:1">gece başka.</div>
  <div class="tek golge" style="margin-top:{px(18)};display:inline-flex;align-items:center;gap:{px(12)};font-size:{px(26)};font-weight:700">
    {TEL.format(s=26 * K, r="#fff")}<b style="font-weight:800">444 10 58</b><span style="opacity:.6">·</span>miaparkocean.com</div>
</div>

<!-- alt zaman çizgisi -->
<div class="a" style="left:{px(P / 2)};top:{px(1328)};width:{px(2 * P)};height:{px(2)};background:linear-gradient(90deg,rgba(255,255,255,.85),rgba(255,207,125,.9) 50%,rgba(146,209,223,.85))"></div>
{cip(0, gunes, "SABAH")}{cip(1, batim, "GÜN BATIMI")}{cip(2, ay, "GECE")}
</body></html>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    g = tempfile.mkdtemp(prefix="grid-ga-")
    zem = zemin(g)
    h = os.path.join(g, "g.html"); open(h, "w", encoding="utf-8").write(html(zem))
    js = os.path.join(g, "r.cjs"); open(js, "w").write(JS)
    png = os.path.join(g, "g.png")
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, h, png, str(W * K), str(H * K)], check=True, env={**os.environ, "NODE_PATH": npm})
    tum = Image.open(png).convert("RGB")
    tum.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "mia-gunduz-aksam-tumu-onizleme.jpg"), quality=90)
    parcalar = []
    for i, (n, ad) in enumerate([(3, "sol"), (2, "orta"), (1, "sag")]):
        parca = tum.crop((i * P * K, 0, (i + 1) * P * K, H * K))
        parca.save(os.path.join(OUT, f"mia-gunduz-aksam-{n}-paylas-{ad}-2160x2880.jpg"), quality=95, subsampling=0)
        kucuk = parca.resize((P, H), Image.LANCZOS)
        kucuk.save(os.path.join(OUT, f"mia-gunduz-aksam-{n}-paylas-{ad}-1080x1440.jpg"), quality=93)
        parcalar.append(kucuk)
    c = Image.new("RGB", (3 * 540 + 12, 720), "white")
    for i, im in enumerate(parcalar):
        c.paste(im.resize((540, 720), Image.LANCZOS), (i * 546, 0))
    c.save(os.path.join(OUT, "mia-gunduz-aksam-profil-gorunumu.jpg"), quality=90)
    print("  → sosyal-medya/grid-gunduz-aksam/")


if __name__ == "__main__":
    main()
