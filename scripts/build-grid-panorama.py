#!/usr/bin/env python3
"""
Instagram 3'lü grid: projenin dış panoraması üç gönderiye bölünür, profilde yan yana tek görüntü olur.
Her gönderide buzlu cam bir fiyat kartı: sol 1+0, orta 2+1 Bahçe Dubleks, sağ 1+1.
Gönderiler 3:4 (1080×1440) — profil ızgarası 3:4 gösterdiği için kırpılmadan birleşir.
Paylaşım sırası: önce SAĞ (3), sonra ORTA (2), en son SOL (1).

    python3.13 scripts/build-grid-panorama.py
"""

import importlib.util
import os
import subprocess
import tempfile

from PIL import Image, ImageEnhance

KOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KOK)
OUT = os.path.join(ROOT, "sosyal-medya", "grid-panorama")
K60 = os.path.join(ROOT, "baski", "brosur-60x26", "kaynak")
K = 2
W, H, P = 3240, 1440, 1080  # tüm tuval ve tek gönderi genişliği
DERIN, BUZ = "#04283a", "#ddf7fa"

_s = importlib.util.spec_from_file_location("fk", os.path.join(KOK, "build-fiyat-kartlari.py"))
fk = importlib.util.module_from_spec(_s); _s.loader.exec_module(fk)
TEL, WA, JS = fk.TEL, fk.WA, fk.JS

FOTO = {
    "1+0": os.path.join(K60, "musteri-1-0-a-2k.png"),
    "2+1": os.path.join(ROOT, "public", "images", "unit-2plus1-a.webp"),
    "1+1": os.path.join(ROOT, "public", "images", "ic-mekan", "05-1plus1-salon.webp"),
}


def hazirla(g):
    yol = {}
    pan = Image.open(os.path.join(K60, "panorama-7k.jpg")).convert("RGB")
    pw, ph = pan.size
    cw = round(ph * W / H)
    x0 = (pw - cw) // 2
    pan = pan.crop((x0, 0, x0 + cw, ph)).resize((W * K, H * K), Image.LANCZOS)
    pan = ImageEnhance.Color(pan).enhance(1.04)
    yol["zemin"] = os.path.join(g, "zemin.jpg"); pan.save(yol["zemin"], quality=93)
    for k, f in FOTO.items():
        im = Image.open(f).convert("RGB"); im.thumbnail((1400, 1400), Image.LANCZOS)
        yol[k] = os.path.join(g, k.replace("+", "-") + ".jpg"); im.save(yol[k], quality=92)
    return yol


def html(yol):
    f = lambda ad: "file://" + os.path.join(ROOT, "brand-source", "fonts", ad)
    logo = "file://" + os.path.join(ROOT, "public", "brand", "vektor", "mia-beyaz.svg")
    px = lambda v: f"{v * K:.2f}px"

    def pill(fiyat, fs):
        return (f'<div class="tek" style="display:inline-block;padding:{px(12)} {px(30)} {px(10)};border-radius:99px;background:#fff;color:{DERIN};'
                f'font-size:{px(fs)};font-weight:800;line-height:1;box-shadow:0 {px(8)} {px(20)} rgba(2,24,36,.25)">{fiyat} <span style="font-size:.6em">TL</span></div>')

    def dikey(x, tip, ad, m2, pes, ayl, odak):
        y, w, h = 500, 560, 890
        return f"""
<div class="a cam" style="left:{px(x)};top:{px(y)};width:{px(w)};height:{px(h)}">
  <div style="position:absolute;left:0;top:{px(38)};width:100%;text-align:center">
    <div class="tek golge" style="font-family:Fr;font-weight:700;font-size:{px(100)};line-height:1">{tip}</div>
    <div class="tek golge" style="margin-top:{px(10)};font-size:{px(32)};font-weight:700;letter-spacing:.05em">{ad}</div>
    <div class="tek" style="margin-top:{px(6)};font-size:{px(21)};font-weight:600;color:{BUZ}">{m2}</div>
    <div class="tek" style="margin-top:{px(26)};font-size:{px(20)};font-weight:700;letter-spacing:.22em;color:{BUZ}">PEŞİNAT</div>
    <div style="margin-top:{px(10)}">{pill(pes, 48)}</div>
    <div class="tek golge" style="margin-top:{px(18)};font-size:{px(28)};font-weight:600">Aylık <b style="font-size:{px(40)};font-weight:800">{ayl} TL</b></div>
  </div>
  <div style="position:absolute;left:{px(20)};right:{px(20)};bottom:{px(20)};height:{px(420)};border-radius:{px(32)};overflow:hidden;box-shadow:0 {px(10)} {px(24)} rgba(2,24,36,.3)">
    <img src="file://{yol[tip]}" style="width:100%;height:100%;object-fit:cover;object-position:{odak};display:block"></div>
</div>"""

    orta = f"""
<div class="a cam" style="left:{px(P + 60)};top:{px(1150)};width:{px(960)};height:{px(240)};display:flex;align-items:center;gap:{px(24)};padding:0 {px(20)} 0 {px(34)}">
  <div style="flex:none;width:{px(250)};text-align:center">
    <div class="tek golge" style="font-family:Fr;font-weight:700;font-size:{px(92)};line-height:1">2+1</div>
    <div class="tek golge" style="margin-top:{px(8)};font-size:{px(27)};font-weight:700;letter-spacing:.04em">Bahçe Dubleks</div>
    <div class="tek" style="margin-top:{px(4)};font-size:{px(19)};font-weight:600;color:{BUZ}">Net 75 m²</div>
  </div>
  <div style="flex:none;width:{px(330)};text-align:center">
    <div class="tek" style="font-size:{px(19)};font-weight:700;letter-spacing:.22em;color:{BUZ}">PEŞİNAT</div>
    <div style="margin-top:{px(10)}">{pill("2.000.000", 42)}</div>
    <div class="tek golge" style="margin-top:{px(14)};font-size:{px(25)};font-weight:600">Aylık <b style="font-size:{px(36)};font-weight:800">50.000 TL</b></div>
  </div>
  <div style="flex:1;height:{px(200)};border-radius:{px(28)};overflow:hidden;box-shadow:0 {px(10)} {px(24)} rgba(2,24,36,.3)">
    <img src="file://{yol['2+1']}" style="width:100%;height:100%;object-fit:cover;object-position:30% 55%;display:block"></div>
</div>"""

    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Fr; src: url("{f('Fraunces-700.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-400.ttf')}"); font-weight: 400; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-600.ttf')}"); font-weight: 600; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-700.ttf')}"); font-weight: 700 800; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{px(W)}; height:{px(H)}; position:relative; overflow:hidden; font-family:Mn,sans-serif; color:#fff; background:{DERIN}; }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.golge {{ text-shadow:0 {px(2)} {px(14)} rgba(2,24,36,.5); }}
.cam {{ border-radius:{px(44)}; background:linear-gradient(160deg,rgba(255,255,255,.30),rgba(255,255,255,.12) 45%,rgba(146,209,223,.14)),
        linear-gradient(180deg,rgba(6,52,74,.14),rgba(6,52,74,.34));
        -webkit-backdrop-filter:blur({px(18)}) saturate(.6) brightness(.92); backdrop-filter:blur({px(18)}) saturate(.6) brightness(.92);
        border:{px(2)} solid rgba(255,255,255,.55); box-shadow:0 {px(24)} {px(60)} rgba(2,24,36,.4), inset 0 {px(2)} 0 rgba(255,255,255,.5); overflow:hidden; }}
</style></head><body>
<img class="a" src="file://{yol['zemin']}" style="left:0;top:0;width:{px(W)};height:{px(H)}">
<div class="a" style="left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,rgba(4,40,58,.58) 0%,rgba(4,40,58,.30) 16%,rgba(4,40,58,0) 32%,
     rgba(4,40,58,0) 74%,rgba(4,40,58,.30) 86%,rgba(4,40,58,.55) 100%)"></div>

<!-- 1. gönderi: logo + 1+0 -->
<img class="a" src="{logo}" style="left:{px(70)};top:{px(52)};width:{px(170)}">
<div class="a" style="left:{px(290)};top:{px(78)}">
  <div class="tek golge" style="font-family:Fr;font-weight:700;font-size:{px(50)};line-height:1.05">Yeni yaşam<br>adresiniz</div>
  <div class="tek" style="margin-top:{px(18)};display:inline-block;padding:{px(10)} {px(22)} {px(9)};border-radius:99px;background:rgba(255,255,255,.16);
       border:{px(1.5)} solid rgba(255,255,255,.55);-webkit-backdrop-filter:blur({px(8)});backdrop-filter:blur({px(8)});font-size:{px(19)};font-weight:700;letter-spacing:.16em">İZMİT · MİA BÖLGESİ</div>
</div>
{dikey(70, "1+0", "Stüdyo", "Net 23 m²", "699.000", "29.900", "40% 55%")}

<!-- 2. gönderi: başlık + 2+1 (kapı ve havuzlar açık kalır) -->
<div class="a" style="left:{px(P)};top:{px(70)};width:{px(P)};text-align:center">
  <div class="tek golge" style="font-family:Fr;font-weight:700;font-size:{px(88)};line-height:1;letter-spacing:-.01em">Her Köşesi Ayrıcalık</div>
  <div class="tek golge" style="margin-top:{px(18)};font-size:{px(27)};font-weight:600"><b style="color:{BUZ};font-weight:800">60 ay sabit taksit</b> · Banka yok · Faiz yok · Kefil yok</div>
</div>
{orta}

<!-- 3. gönderi: iletişim + 1+1 -->
<div class="a" style="left:{px(2 * P)};top:{px(56)};width:{px(P - 70)};display:flex;flex-direction:column;align-items:flex-end;gap:{px(16)}">
  <div class="cam" style="position:relative;height:{px(96)};border-radius:99px;display:flex;align-items:center;gap:{px(18)};padding:0 {px(40)}">
    <span class="tek" style="font-family:Fr;font-weight:700;font-size:{px(38)}">Hemen Arayın</span>
    <span style="width:{px(2)};height:{px(44)};background:rgba(255,255,255,.6)"></span>
    {TEL.format(s=34 * K, r="#fff")}<span class="tek" style="font-size:{px(42)};font-weight:800">444 10 58</span></div>
  <div class="tek golge" style="display:flex;align-items:center;gap:{px(10)};font-size:{px(26)};font-weight:700;margin-right:{px(14)}">{WA.format(s=28 * K)}0540 028 00 41</div>
  <div class="tek golge" style="font-size:{px(24)};font-weight:700;margin-right:{px(14)};margin-top:{px(-6)}">miaparkocean.com · Tilda İnşaat güvencesiyle</div>
</div>
{dikey(2 * P + 450, "1+1", "Daire", "Net 36 m²", "999.000", "39.900", "45% 55%")}
</body></html>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    g = tempfile.mkdtemp(prefix="grid-")
    yol = hazirla(g)
    h = os.path.join(g, "g.html"); open(h, "w", encoding="utf-8").write(html(yol))
    js = os.path.join(g, "r.cjs"); open(js, "w").write(JS)
    png = os.path.join(g, "g.png")
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, h, png, str(W * K), str(H * K)], check=True, env={**os.environ, "NODE_PATH": npm})
    tum = Image.open(png).convert("RGB")
    tum.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "mia-grid-tumu-onizleme.jpg"), quality=90)
    sira = {1: 3, 2: 2, 3: 1}  # soldan sağa parça → paylaşım sırası
    for i in range(3):
        parca = tum.crop((i * P * K, 0, (i + 1) * P * K, H * K))
        ad = f"mia-grid-{sira[i + 1]}-paylas-{['sol', 'orta', 'sag'][i]}"
        parca.save(os.path.join(OUT, ad + "-2160x2880.jpg"), quality=95, subsampling=0)
        parca.resize((P, H), Image.LANCZOS).save(os.path.join(OUT, ad + "-1080x1440.jpg"), quality=93)
    print("  →", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
