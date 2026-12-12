#!/usr/bin/env python3
"""
Instagram 3'lü grid — YAŞAM ALANLARI (fiyatsız). Bloklar arası avlunun kuşbakışı görünümü üç gönderiye bölünür.
Sol: başlık + Kapalı Yüzme Havuzu kartı · Orta: avluda süs havuzları / merkezi avlu işaretleri + donatı paneli ·
Sağ: iletişim + Çocuk Oyun Parkı kartı. Donatılar sitedeki ve broşürdeki listeden.
Gönderiler 3:4 (1080×1440). Paylaşım sırası: önce SAĞ (1), sonra ORTA (2), en son SOL (3).

    python3.13 scripts/build-grid-yasam.py
"""

import importlib.util
import os
import subprocess
import tempfile

from PIL import Image, ImageEnhance

KOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KOK)
OUT = os.path.join(ROOT, "sosyal-medya", "grid-yasam")
K = 2
W, H, P = 3240, 1440, 1080
DERIN, PETROL, AQUA, BUZ = "#04283a", "#095678", "#92d1df", "#ddf7fa"

_s = importlib.util.spec_from_file_location("fk", os.path.join(KOK, "build-fiyat-kartlari.py"))
fk = importlib.util.module_from_spec(_s); _s.loader.exec_module(fk)
JS, TEL = fk.JS, fk.TEL

KAPALI = os.path.join(ROOT, "baski", "brosur-60x26", "kaynak", "kapali-havuz.jpg")
PARK = os.path.join(ROOT, "public", "images", "ic-mekan", "19-cocuk-oyun-parki.webp")
IKON = {
    "buhar": '<path d="M8 3c-1.5 2 1.5 3 0 5M12 3c-1.5 2 1.5 3 0 5M16 3c-1.5 2 1.5 3 0 5"/><path d="M4 12h16v3a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/>',
    "dambil": '<path d="M6.5 6.5v11M17.5 6.5v11M3 9v6M21 9v6M6.5 12h11"/>',
    "otopark": '<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M9.5 17V7h3.5a3 3 0 0 1 0 6H9.5"/>',
    "kalkan": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.3 7.5 9.5 4.3-1.2 7.5-4.9 7.5-9.5V6z"/><path d="m8.8 12 2.2 2.2 4.2-4.4"/>',
}
DONATI = [("buhar", "Sauna ve Türk Hamamı"), ("dambil", "Fitness Salonu"), ("otopark", "Kapalı Otopark"), ("kalkan", "7/24 Güvenlik")]
ISARET = [("Süs Havuzları", (1300, 985)), ("Merkezi Avlu", (1712, 905))]


def hazirla(g):
    yol = {}
    im = Image.open(os.path.join(ROOT, "signage-source", "courtyard-pools.jpg")).convert("RGB")
    w, h = im.size
    nh = round(w * H / W); y0 = (h - nh) // 2
    im = im.crop((0, y0, w, y0 + nh)).resize((W * K, H * K), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.05)
    yol["zemin"] = os.path.join(g, "zemin.jpg"); im.save(yol["zemin"], quality=93)
    for ad, f in (("kapali", KAPALI), ("park", PARK)):
        p = Image.open(f).convert("RGB"); p.thumbnail((1600, 1600), Image.LANCZOS)
        yol[ad] = os.path.join(g, ad + ".jpg"); p.save(yol[ad], quality=92)
    return yol


def html(yol):
    f = lambda ad: "file://" + os.path.join(ROOT, "brand-source", "fonts", ad)
    logo = "file://" + os.path.join(ROOT, "public", "brand", "vektor", "mia-beyaz.svg")
    px = lambda v: f"{v * K:.2f}px"
    ikon = lambda ad, s: (f'<svg viewBox="0 0 24 24" style="width:{px(s)};height:{px(s)};flex:none" fill="none" stroke="#fff" stroke-width="1.9" '
                          f'stroke-linecap="round" stroke-linejoin="round">{IKON[ad]}</svg>')

    def kart(x, y, foto, odak, baslik, alt):
        w, h = 560, 800
        return f"""
<div class="a cam" style="left:{px(x)};top:{px(y)};width:{px(w)};height:{px(h)};border-radius:{px(40)}">
  <div style="position:absolute;left:{px(18)};right:{px(18)};top:{px(18)};height:{px(590)};border-radius:{px(28)};overflow:hidden;box-shadow:0 {px(10)} {px(24)} rgba(2,24,36,.3)">
    <img src="file://{yol[foto]}" style="width:100%;height:100%;object-fit:cover;object-position:{odak};display:block"></div>
  <div style="position:absolute;left:0;right:0;bottom:{px(34)};text-align:center">
    <div class="tek golge" style="font-family:Fr;font-weight:700;font-size:{px(44)};line-height:1.05">{baslik}</div>
    <div class="tek" style="margin-top:{px(12)};font-size:{px(22)};font-weight:700;letter-spacing:.16em;color:{BUZ}">{alt}</div>
  </div>
</div>"""

    isaret = ""
    for ad, (x, y) in ISARET:
        isaret += (f'<div class="a" style="left:{px(x - 14)};top:{px(y - 14)};width:{px(28)};height:{px(28)};border-radius:50%;background:rgba(255,255,255,.35)"></div>'
                   f'<div class="a" style="left:{px(x - 7)};top:{px(y - 7)};width:{px(14)};height:{px(14)};border-radius:50%;background:#fff;box-shadow:0 0 {px(12)} rgba(255,255,255,.8)"></div>'
                   f'<div class="a" style="left:{px(x - 1)};top:{px(y - 92)};width:{px(2)};height:{px(80)};background:linear-gradient(180deg,rgba(255,255,255,.2),#fff)"></div>'
                   f'<div class="a cam tek" style="left:{px(x - 170)};top:{px(y - 150)};width:{px(340)};height:{px(56)};border-radius:99px;display:flex;align-items:center;'
                   f'justify-content:center;font-size:{px(22)};font-weight:800;letter-spacing:.16em">{ad.replace("i", "İ").upper()}</div>')

    donati = "".join(f'<div style="display:flex;align-items:center;gap:{px(14)}">'
                     f'<span style="width:{px(54)};height:{px(54)};border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;'
                     f'background:rgba(255,255,255,.16);border:{px(1.5)} solid rgba(255,255,255,.5)">{ikon(i, 28)}</span>'
                     f'<span class="tek" style="font-size:{px(25)};font-weight:700">{ad}</span></div>' for i, ad in DONATI)

    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Fr; src: url("{f('Fraunces-700.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-600.ttf')}"); font-weight: 600; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-700.ttf')}"); font-weight: 700 800; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{px(W)}; height:{px(H)}; position:relative; overflow:hidden; font-family:Mn,sans-serif; color:#fff; background:{DERIN}; }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.golge {{ text-shadow:0 {px(2)} {px(18)} rgba(2,24,36,.6),0 0 {px(4)} rgba(2,24,36,.35); }}
.cam {{ background:linear-gradient(160deg,rgba(255,255,255,.28),rgba(255,255,255,.1) 45%,rgba(146,209,223,.12)),linear-gradient(180deg,rgba(6,52,74,.2),rgba(6,52,74,.42));
        -webkit-backdrop-filter:blur({px(18)}) saturate(.7) brightness(.9); backdrop-filter:blur({px(18)}) saturate(.7) brightness(.9);
        border:{px(2)} solid rgba(255,255,255,.55); box-shadow:0 {px(22)} {px(56)} rgba(2,24,36,.4), inset 0 {px(2)} 0 rgba(255,255,255,.45); }}
</style></head><body>
<img class="a" src="file://{yol['zemin']}" style="left:0;top:0;width:{px(W)};height:{px(H)}">
<div class="a" style="left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,rgba(4,40,58,.62) 0%,rgba(4,40,58,.3) 20%,rgba(4,40,58,0) 36%,
     rgba(4,40,58,0) 70%,rgba(4,40,58,.45) 100%)"></div>

<!-- 1: başlık + kapalı havuz -->
<div class="a" style="left:{px(70)};top:{px(52)}">
  <img src="{logo}" style="width:{px(140)};display:block">
  <div class="tek golge" style="margin-top:{px(26)};font-size:{px(21)};font-weight:800;letter-spacing:.3em;color:{BUZ}">SOSYAL YAŞAM ALANLARI</div>
  <div class="tek golge" style="margin-top:{px(10)};font-family:Fr;font-weight:700;font-size:{px(80)};line-height:1.02">Tatil değil,<br>burası eviniz.</div>
</div>
{kart(70, 570, "kapali", "50% 60%", "Kapalı Yüzme Havuzu", "YAZ KIŞ YÜZME KEYFİ")}

<!-- 2: avlu işaretleri + donatılar -->
{isaret}
<div class="a cam" style="left:{px(P + 70)};top:{px(1170)};width:{px(P - 140)};height:{px(200)};border-radius:{px(34)};padding:{px(28)} {px(40)};
     display:grid;grid-template-columns:1fr 1fr;row-gap:{px(22)};column-gap:{px(20)};align-content:center">{donati}</div>

<!-- 3: iletişim + çocuk parkı -->
<div class="a cam tek" style="right:{px(70)};top:{px(56)};height:{px(86)};border-radius:99px;display:flex;align-items:center;gap:{px(16)};padding:0 {px(34)}">
  {TEL.format(s=30 * K, r="#fff")}<span style="font-size:{px(38)};font-weight:800">444 10 58</span>
  <span style="width:{px(2)};height:{px(36)};background:rgba(255,255,255,.5)"></span>
  <span style="font-size:{px(26)};font-weight:700">miaparkocean.com</span></div>
{kart(W - 70 - 560, 570, "park", "60% 60%", "Çocuk Oyun Parkı", "ÇOCUKLARINIZ İÇİN")}
</body></html>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    g = tempfile.mkdtemp(prefix="grid-yasam-")
    yol = hazirla(g)
    h = os.path.join(g, "g.html"); open(h, "w", encoding="utf-8").write(html(yol))
    js = os.path.join(g, "r.cjs"); open(js, "w").write(JS)
    png = os.path.join(g, "g.png")
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, h, png, str(W * K), str(H * K)], check=True, env={**os.environ, "NODE_PATH": npm})
    tum = Image.open(png).convert("RGB")
    tum.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "mia-yasam-tumu-onizleme.jpg"), quality=90)
    parcalar = []
    for i, (n, ad) in enumerate([(3, "sol"), (2, "orta"), (1, "sag")]):
        parca = tum.crop((i * P * K, 0, (i + 1) * P * K, H * K))
        parca.save(os.path.join(OUT, f"mia-yasam-{n}-paylas-{ad}-2160x2880.jpg"), quality=95, subsampling=0)
        kucuk = parca.resize((P, H), Image.LANCZOS)
        kucuk.save(os.path.join(OUT, f"mia-yasam-{n}-paylas-{ad}-1080x1440.jpg"), quality=93)
        parcalar.append(kucuk)
    c = Image.new("RGB", (3 * 540 + 12, 720), "white")
    for i, im in enumerate(parcalar):
        c.paste(im.resize((540, 720), Image.LANCZOS), (i * 546, 0))
    c.save(os.path.join(OUT, "mia-yasam-profil-gorunumu.jpg"), quality=90)
    print("  → sosyal-medya/grid-yasam/")


if __name__ == "__main__":
    main()
