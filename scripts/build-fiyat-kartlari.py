#!/usr/bin/env python3
"""
Fiyatlı sosyal medya görseli: arkada projenin fotoğrafı, üstte başlık, buzlu cam üç kart (1+0, 2+1, 1+1) — her kartta
peşinat, aylık taksit ve daire içi fotoğraf; altta "Hemen arayın" butonu ve iletişim şeridi.
Marka: petrol paleti, Fraunces + Manrope, asıl logo. Çıktı 1080×1350 ve 2160×2700.

    python3.13 scripts/build-fiyat-kartlari.py
"""

import os
import subprocess
import tempfile

from PIL import Image, ImageEnhance

KOK = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KOK)
OUT = os.path.join(ROOT, "sosyal-medya", "fiyat-kartlari")
K = 2
DERIN, PETROL, OKYANUS, AQUA, BUZ = "#04283a", "#095678", "#1a7496", "#92d1df", "#ddf7fa"
K60 = os.path.join(ROOT, "baski", "brosur-60x26", "kaynak")

KART = [  # tip, ad, peşinat, aylık, fotoğraf, konum (x, y), fotoğraf odağı
    ("1+0", "Stüdyo", "699.000", "29.900", os.path.join(K60, "musteri-1-0-a-2k.png"), (44, 560), "40% 55%"),
    ("2+1", "Bahçe Dubleks", "2.000.000", "50.000", os.path.join(ROOT, "public", "images", "unit-2plus1-a.webp"), (386, 650), "30% 55%"),
    ("1+1", "Daire", "999.000", "39.900", os.path.join(ROOT, "public", "images", "ic-mekan", "05-1plus1-salon.webp"), (728, 560), "45% 55%"),
]
KW, KH = 308, 520


def hazirla(g):
    yol = {}
    zemin = Image.open(os.path.join(K60, "kapak-gunduz-4k.png")).convert("RGB")
    zemin = ImageEnhance.Color(zemin).enhance(1.08)
    yol["zemin"] = os.path.join(g, "zemin.jpg"); zemin.save(yol["zemin"], quality=93)
    for i, k in enumerate(KART):
        im = Image.open(k[4]).convert("RGB")
        im.thumbnail((1400, 1400), Image.LANCZOS)
        yol[f"f{i}"] = os.path.join(g, f"f{i}.jpg"); im.save(yol[f"f{i}"], quality=92)
    return yol


TEL = ('<svg viewBox="0 0 24 24" style="width:{s}px;height:{s}px;flex:none" fill="none" stroke="{r}" stroke-width="2.2" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3'
       'a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>')
WA = ('<svg viewBox="0 0 24 24" style="width:{s}px;height:{s}px;flex:none;fill:#fff"><path d="M17.5 14.4c-.3-.2-1.7-.8-2-.9-.3-.1-.5-.2-.7.2-.2.3-.7.9-.9 1.1'
      '-.2.2-.3.2-.6.1-.3-.2-1.2-.5-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.5.1-.6.1-.1.3-.3.4-.5.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.1-.7-1.6-.9-2.2-.2-.6-.5-.5-.7-.5h-.6'
      'c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.4s1.1 2.8 1.2 3c.2.2 2.1 3.2 5 4.5.7.3 1.2.5 1.7.6.7.2 1.3.2 1.8.1.6-.1 1.7-.7 1.9-1.4.2-.7.2-1.2.2-1.4-.1-.1-.3-.2-.6-.3z'
      'M12 2C6.5 2 2 6.5 2 12c0 1.8.5 3.5 1.3 4.9L2 22l5.3-1.4C8.7 21.5 10.3 22 12 22c5.5 0 10-4.5 10-10S17.5 2 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3.1.8'
      '.8-3-.2-.3C4.1 15 3.7 13.5 3.7 12c0-4.6 3.7-8.3 8.3-8.3s8.3 3.7 8.3 8.3-3.7 8.2-8.3 8.2z"/></svg>')


def kart(i, tip, ad, pes, ayl, pos, odak, yol, px):
    x, y = pos
    return f"""
<div class="a cam" style="left:{px(x)};top:{px(y)};width:{px(KW)};height:{px(KH)}">
  <div style="position:absolute;left:0;top:{px(26)};width:100%;text-align:center">
    <div class="tek" style="font-family:Fr;font-weight:700;font-size:{px(58)};line-height:1;text-shadow:0 {px(2)} {px(14)} rgba(2,24,36,.45)">{tip}</div>
    <div class="tek" style="margin-top:{px(6)};font-size:{px(21)};font-weight:700;letter-spacing:.06em;text-shadow:0 {px(1)} {px(8)} rgba(2,24,36,.5)">{ad}</div>
    <div class="tek" style="margin-top:{px(16)};font-size:{px(15)};font-weight:700;letter-spacing:.2em;color:{BUZ}">PEŞİNAT</div>
    <div style="margin:{px(6)} auto 0;display:inline-block;padding:{px(9)} {px(22)} {px(8)};border-radius:99px;background:#fff;color:{DERIN};
         font-size:{px(30 if len(pes) < 9 else 26)};font-weight:800;line-height:1;box-shadow:0 {px(6)} {px(16)} rgba(2,24,36,.25)">{pes} <span style="font-size:.62em">TL</span></div>
    <div class="tek" style="margin-top:{px(12)};font-size:{px(19)};font-weight:600">Aylık <b style="font-size:{px(26)};font-weight:800">{ayl} TL</b></div>
  </div>
  <div style="position:absolute;left:{px(14)};right:{px(14)};bottom:{px(14)};height:{px(212)};border-radius:{px(26)};overflow:hidden;box-shadow:0 {px(8)} {px(20)} rgba(2,24,36,.3)">
    <img src="file://{yol[f'f{i}']}" style="width:100%;height:100%;object-fit:cover;object-position:{odak};display:block"></div>
</div>"""


def html(yol):
    f = lambda ad: "file://" + os.path.join(ROOT, "brand-source", "fonts", ad)
    logo = "file://" + os.path.join(ROOT, "public", "brand", "vektor", "mia-beyaz.svg")
    s = K
    px = lambda v: f"{v * s:.2f}px"
    kartlar = "".join(kart(i, *k[:4], k[5], k[6], yol, px) for i, k in enumerate(KART))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Fr; src: url("{f('Fraunces-700.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-400.ttf')}"); font-weight: 400; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-600.ttf')}"); font-weight: 600; }}
@font-face {{ font-family: Mn; src: url("{f('Manrope-700.ttf')}"); font-weight: 700 800; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{px(1080)}; height:{px(1350)}; position:relative; overflow:hidden; font-family:Mn,sans-serif; color:#fff; background:{DERIN}; }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.cam {{ border-radius:{px(38)}; background:linear-gradient(160deg,rgba(255,255,255,.30),rgba(255,255,255,.12) 45%,rgba(146,209,223,.14)),
        linear-gradient(180deg,rgba(6,52,74,.10),rgba(6,52,74,.30));
        -webkit-backdrop-filter:blur({px(16)}) saturate(.6) brightness(.95); backdrop-filter:blur({px(16)}) saturate(.6) brightness(.95);
        border:{px(2)} solid rgba(255,255,255,.55); box-shadow:0 {px(20)} {px(50)} rgba(2,24,36,.35), inset 0 {px(2)} 0 rgba(255,255,255,.5); overflow:hidden; }}
</style></head><body>
<!-- zemin: proje fotoğrafı; alt kısmı bulanık -->
<img class="a" src="file://{yol['zemin']}" style="left:0;top:{px(-250)};width:{px(1080)};height:{px(1904)};object-fit:cover;object-position:50% 0%">
<img class="a" src="file://{yol['zemin']}" style="left:0;top:{px(-250)};width:{px(1080)};height:{px(1904)};object-fit:cover;object-position:50% 0%;filter:blur({px(10)});
     -webkit-mask-image:linear-gradient(180deg,transparent 0,transparent 58%,#000 74%);mask-image:linear-gradient(180deg,transparent 0,transparent 58%,#000 74%)">
<div class="a" style="left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,rgba(4,40,58,.62) 0%,rgba(4,40,58,.22) 20%,rgba(4,40,58,0) 32%,
     rgba(4,40,58,0) 56%,rgba(4,40,58,.38) 76%,rgba(4,40,58,.82) 100%)"></div>
<!-- üst: logo ve başlık -->
<img class="a" src="{logo}" style="left:{px(46)};top:{px(36)};width:{px(118)}">
<div class="a tek" style="right:{px(46)};top:{px(52)};padding:{px(10)} {px(20)} {px(9)};border-radius:99px;background:rgba(255,255,255,.16);border:{px(1.5)} solid rgba(255,255,255,.5);
     -webkit-backdrop-filter:blur({px(8)});backdrop-filter:blur({px(8)});font-size:{px(17)};font-weight:700;letter-spacing:.14em">İZMİT · MİA BÖLGESİ</div>
<div class="a" style="left:0;top:{px(150)};width:{px(1080)};text-align:center">
  <div class="tek" style="font-family:Fr;font-weight:700;font-size:{px(82)};line-height:1;letter-spacing:-.01em;color:#fff;text-shadow:0 {px(4)} {px(24)} rgba(2,24,36,.55)">Her Köşesi Ayrıcalık</div>
  <div class="tek" style="margin-top:{px(14)};font-size:{px(26)};font-weight:600;text-shadow:0 {px(2)} {px(12)} rgba(2,24,36,.6)">
    <b style="color:{BUZ};font-weight:800">60 ay sabit taksit</b> · Banka yok · Faiz yok · Kefil yok</div>
</div>
{kartlar}
<!-- buton -->
<div class="a cam" style="left:{px(250)};top:{px(1196)};width:{px(580)};height:{px(84)};border-radius:99px;display:flex;align-items:center;justify-content:center;gap:{px(16)}">
  <span class="tek" style="font-family:Fr;font-weight:700;font-size:{px(36)}">Hemen Arayın</span>
  <span style="width:{px(2)};height:{px(38)};background:rgba(255,255,255,.6)"></span>
  {TEL.format(s=30 * s, r="#fff")}<span class="tek" style="font-size:{px(36)};font-weight:800;letter-spacing:.02em">444 10 58</span></div>
<!-- iletişim şeridi -->
<div class="a" style="left:0;top:{px(1300)};width:{px(1080)};display:flex;align-items:center;justify-content:center;gap:{px(26)};font-size:{px(19)};font-weight:700">
  <span class="tek" style="display:flex;align-items:center;gap:{px(8)}">{WA.format(s=22 * s)}0540 028 00 41</span>
  <span style="width:{px(1.5)};height:{px(20)};background:rgba(255,255,255,.55)"></span>
  <span class="tek">miaparkocean.com</span>
  <span style="width:{px(1.5)};height:{px(20)};background:rgba(255,255,255,.55)"></span>
  <span class="tek">Tilda İnşaat güvencesiyle</span></div>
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
  await s.waitForTimeout(300);
  await s.screenshot({ path: png });
  await t.close();
})();
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    g = tempfile.mkdtemp(prefix="fiyat-kart-")
    yol = hazirla(g)
    h = os.path.join(g, "g.html"); open(h, "w", encoding="utf-8").write(html(yol))
    js = os.path.join(g, "r.cjs"); open(js, "w").write(JS)
    png = os.path.join(g, "g.png")
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, h, png, str(1080 * K), str(1350 * K)], check=True, env={**os.environ, "NODE_PATH": npm})
    son = Image.open(png).convert("RGB")
    son.save(os.path.join(OUT, "mia-fiyat-kartlari-2160x2700.jpg"), quality=95, subsampling=0)
    son.resize((1080, 1350), Image.LANCZOS).save(os.path.join(OUT, "mia-fiyat-kartlari-1080x1350.jpg"), quality=93)
    print("  → sosyal-medya/fiyat-kartlari/mia-fiyat-kartlari-1080x1350.jpg, -2160x2700.jpg")


if __name__ == "__main__":
    main()
