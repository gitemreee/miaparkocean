#!/usr/bin/env python3
"""
Instagram 3'lü grid — KONUM (fiyatsız). İzmit Körfezi'nin akşam hava görünümü üç gönderiye bölünür; projeden
çıkan ışıklı rotalar yakındaki noktalara uzanır. Gönderiler 3:4 (1080×1440).
Akşam görseli: baski/brosur-60x26/kaynak/lokasyon-4k.png'den Higgsfield (gpt_image_2_6) ile mavi saate çevrildi.
İğne yeri ve yer adları broşürdeki (müşterinin Canva'sından alınan) konumlardan; süreler broşürdeki YAKIN listesinden.
Paylaşım sırası: önce SAĞ (1), sonra ORTA (2), en son SOL (3).

    python3.13 scripts/build-grid-konum.py
"""

import importlib.util
import os
import subprocess
import tempfile

from PIL import Image, ImageEnhance

KOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KOK)
OUT = os.path.join(ROOT, "sosyal-medya", "grid-konum")
K = 2
W, H, P = 3240, 1440, 1080
DERIN, PETROL, AQUA, BUZ = "#04283a", "#095678", "#92d1df", "#ddf7fa"

_s = importlib.util.spec_from_file_location("fk", os.path.join(KOK, "build-fiyat-kartlari.py"))
fk = importlib.util.module_from_spec(_s); _s.loader.exec_module(fk)
JS, TEL = fk.JS, fk.TEL

PIN = (1784, 891)
# (etiket, süre, hedef nokta, etiketin yeri: üst/alt/sol/sağ, eğri kontrol noktası)
ROTA = [
    ("İzmit Sahili", "2 dk", (1410, 797), "ust", (1560, 800)),
    ("D-100 Karayolu", "1 dk", (1560, 1052), "alt", (1650, 1010)),
    ("Şehir Merkezi", "5 dk", (2888, 1005), "ust", (2350, 1010)),
    ("Seka Park", "", (2901, 414), "ust", (2300, 560)),
    ("Başiskele Sahili", "", (527, 615), "ust", (1000, 900)),
]
YAKIN = [("41 Burda AVM", "2 dk"), ("İzmit Outlet", "2 dk"), ("Şehir Hastanesi", "5 dk"),
         ("TEM Otoyolu", "5 dk"), ("Symbol AVM", "7 dk"), ("Kocaeli Üniversitesi", "10 dk")]


def hazirla(g):
    im = Image.open(os.path.join(OUT, "kaynak", "lokasyon-aksam-hf.png")).convert("RGB")
    w, h = im.size
    cw = round(h * W / H); x0 = (w - cw) // 2
    im = im.crop((x0, 0, x0 + cw, h)).resize((W * K, H * K), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    yol = os.path.join(g, "zemin.jpg"); im.save(yol, quality=93)
    return yol


def html(zemin):
    f = lambda ad: "file://" + os.path.join(ROOT, "brand-source", "fonts", ad)
    logo = "file://" + os.path.join(ROOT, "public", "brand", "vektor", "mia-beyaz.svg")
    px = lambda v: f"{v * K:.2f}px"
    px0, py0 = PIN

    # ışıklı rotalar (SVG, tuval birimiyle)
    yollar = ""
    for _, _, (tx, ty), _, (cx, cy) in ROTA:
        d = f"M{px0},{py0} Q{cx},{cy} {tx},{ty}"
        yollar += (f'<path d="{d}" stroke="#ffb54a" stroke-width="16" opacity=".35" filter="url(#bl)"/>'
                   f'<path d="{d}" stroke="#ffcf7d" stroke-width="5" opacity=".9"/>'
                   f'<path d="{d}" stroke="#fff6e2" stroke-width="1.8"/>')
        yollar += (f'<circle cx="{tx}" cy="{ty}" r="15" fill="#ffcf7d" opacity=".35" filter="url(#bl)"/>'
                   f'<circle cx="{tx}" cy="{ty}" r="7" fill="#fff6e2"/>')
    svg = (f'<svg class="a" style="left:0;top:0;width:{px(W)};height:{px(H)}" viewBox="0 0 {W} {H}" fill="none" stroke-linecap="round">'
           f'<defs><filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>'
           f'<radialGradient id="hl"><stop offset="0" stop-color="#ffd58c" stop-opacity=".75"/><stop offset="1" stop-color="#ffb54a" stop-opacity="0"/></radialGradient></defs>'
           f'<ellipse cx="{px0}" cy="{py0}" rx="190" ry="62" fill="url(#hl)"/>'
           f'<ellipse cx="{px0}" cy="{py0}" rx="120" ry="38" stroke="#ffcf7d" stroke-width="3" opacity=".9"/>'
           f'<ellipse cx="{px0}" cy="{py0}" rx="70" ry="22" stroke="#fff6e2" stroke-width="2.4"/>'
           f'{yollar}</svg>')

    # etiketler: uç noktadan ince çizgiyle yukarı/aşağı
    et = ""
    for ad, sure, (tx, ty), yer, _ in ROTA:
        boy = 78
        ust = yer == "ust"
        cy1, cy2 = (ty - boy, ty - 12) if ust else (ty + 12, ty + boy)
        et += f'<div class="a" style="left:{px(tx - 1)};top:{px(cy1)};width:{px(2)};height:{px(cy2 - cy1)};background:linear-gradient(180deg,rgba(255,246,226,.2),#fff6e2)"></div>'
        ty2 = cy1 - 52 if ust else cy2 + 8
        sure_html = (f'<span style="margin-left:{px(12)};padding:{px(6)} {px(13)} {px(5)};border-radius:99px;background:#fff;color:{DERIN};'
                     f'font-size:{px(22)};font-weight:800;letter-spacing:0">{sure}</span>') if sure else ""
        et += (f'<div class="a tek isik" style="left:{px(tx - 400)};top:{px(ty2)};width:{px(800)};display:flex;justify-content:center;align-items:center;'
               f'font-size:{px(24)};font-weight:800;letter-spacing:.14em">{ad.replace("i", "İ").upper()}{sure_html}</div>')

    # iğne: petrol damla, içinde beyaz logo
    R, Hh = 92, 236
    damla = f"M{R},{Hh} C{R * .5},{Hh * .74} 0,{Hh * .6} 0,{R} A{R},{R} 0 1 1 {2 * R},{R} C{2 * R},{Hh * .6} {R * 1.5},{Hh * .74} {R},{Hh} Z"
    igne = (f'<svg class="a" style="left:{px(px0 - R)};top:{px(py0 - Hh)};width:{px(2 * R)};height:{px(Hh)};overflow:visible;'
            f'filter:drop-shadow(0 0 {px(18)} rgba(255,207,125,.75)) drop-shadow(0 {px(10)} {px(18)} rgba(0,0,0,.45))" viewBox="0 0 {2 * R} {Hh}">'
            f'<defs><linearGradient id="dg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PETROL}"/><stop offset="1" stop-color="{DERIN}"/></linearGradient></defs>'
            f'<path d="{damla}" fill="url(#dg)" stroke="#ffe3ad" stroke-width="4"/></svg>'
            f'<img class="a" src="{logo}" style="left:{px(px0 - 62)};top:{px(py0 - Hh + R - 52)};width:{px(124)}">'
            f'<div class="a tek isik" style="left:{px(px0 - 400)};top:{px(py0 + 52)};width:{px(800)};text-align:center;font-family:Fr;font-weight:700;'
            f'font-size:{px(44)};letter-spacing:.04em">MİA PARK OCEAN</div>')

    liste = "".join(f'<div style="display:flex;justify-content:space-between;align-items:center;gap:{px(16)};padding:{px(11)} 0;'
                    f'border-bottom:{px(1.5)} solid rgba(255,255,255,{.25 if i < len(YAKIN) - 2 else 0})">'
                    f'<span class="tek" style="font-size:{px(23)};font-weight:700">{ad}</span>'
                    f'<span class="tek" style="font-size:{px(24)};font-weight:800;color:#ffe3ad">{s}</span></div>'
                    for i, (ad, s) in enumerate(YAKIN))

    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Fr; src: url("{f('Fraunces-700.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-600.ttf')}"); font-weight: 600; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-700.ttf')}"); font-weight: 700 800; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{px(W)}; height:{px(H)}; position:relative; overflow:hidden; font-family:Mn,sans-serif; color:#fff; background:{DERIN}; }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.isik {{ text-shadow:0 0 {px(10)} rgba(2,20,32,.95),0 0 {px(3)} rgba(2,20,32,.9),0 {px(2)} {px(12)} rgba(0,0,0,.6); }}
.cam {{ background:linear-gradient(160deg,rgba(255,255,255,.20),rgba(255,255,255,.06)),rgba(4,40,58,.38);
        -webkit-backdrop-filter:blur({px(16)}) saturate(.8); backdrop-filter:blur({px(16)}) saturate(.8);
        border:{px(1.5)} solid rgba(255,255,255,.4); box-shadow:0 {px(20)} {px(50)} rgba(0,0,0,.35); }}
</style></head><body>
<img class="a" src="file://{zemin}" style="left:0;top:0;width:{px(W)};height:{px(H)}">
<div class="a" style="left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,rgba(2,22,34,.55) 0%,rgba(2,22,34,.15) 26%,rgba(2,22,34,0) 40%,
     rgba(2,22,34,0) 72%,rgba(2,22,34,.45) 100%)"></div>
{svg}
{et}
{igne}

<!-- 1. gönderi: başlık -->
<div class="a" style="left:{px(72)};top:{px(64)}">
  <img src="{logo}" style="width:{px(150)};display:block">
  <div class="tek isik" style="margin-top:{px(30)};font-size:{px(21)};font-weight:800;letter-spacing:.3em;color:#ffe3ad">KONUM · İZMİT MİA BÖLGESİ</div>
  <div class="tek isik" style="margin-top:{px(14)};font-family:Fr;font-weight:700;font-size:{px(84)};line-height:1.02">Her şeye<br>dakikalar içinde.</div>
</div>
<div class="a tek" style="left:{px(P)};top:{px(300)};width:{px(P)};text-align:center;font-family:Fr;font-style:italic;font-size:{px(34)};letter-spacing:.24em;color:rgba(221,247,250,.8)">İzmit Körfezi</div>

<!-- 3. gönderi: iletişim + yakın noktalar -->
<div class="a cam tek" style="right:{px(70)};top:{px(60)};height:{px(86)};border-radius:99px;display:flex;align-items:center;gap:{px(16)};padding:0 {px(34)}">
  {TEL.format(s=30 * K, r="#fff")}<span style="font-size:{px(38)};font-weight:800">444 10 58</span>
  <span style="width:{px(2)};height:{px(36)};background:rgba(255,255,255,.5)"></span>
  <span style="font-size:{px(26)};font-weight:700">miaparkocean.com</span></div>
<div class="a cam" style="left:{px(2 * P + 380)};top:{px(1090)};width:{px(630)};border-radius:{px(32)};padding:{px(22)} {px(34)} {px(16)};
     display:grid;grid-template-columns:1fr 1fr;column-gap:{px(34)}">{liste}</div>
</body></html>"""


def main():
    g = tempfile.mkdtemp(prefix="grid-konum-")
    zemin = hazirla(g)
    h = os.path.join(g, "g.html"); open(h, "w", encoding="utf-8").write(html(zemin))
    js = os.path.join(g, "r.cjs"); open(js, "w").write(JS)
    png = os.path.join(g, "g.png")
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, h, png, str(W * K), str(H * K)], check=True, env={**os.environ, "NODE_PATH": npm})
    tum = Image.open(png).convert("RGB")
    tum.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "mia-konum-tumu-onizleme.jpg"), quality=90)
    sira = {0: (3, "sol"), 1: (2, "orta"), 2: (1, "sag")}
    for i in range(3):
        n, ad = sira[i]
        parca = tum.crop((i * P * K, 0, (i + 1) * P * K, H * K))
        parca.save(os.path.join(OUT, f"mia-konum-{n}-paylas-{ad}-2160x2880.jpg"), quality=95, subsampling=0)
        parca.resize((P, H), Image.LANCZOS).save(os.path.join(OUT, f"mia-konum-{n}-paylas-{ad}-1080x1440.jpg"), quality=93)
    print("  →", sorted(x for x in os.listdir(OUT) if x.endswith(".jpg")))


if __name__ == "__main__":
    main()
