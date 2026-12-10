#!/usr/bin/env python3
"""
Fuar afişi, yeni yerleşim: organizatör afişinin öğeleri aynı (başlık, alt başlık, tarih, İstanbul silüeti, WOW Hotel,
konum, stand numarası) ama silüet küçültüldü; ROCSHOMES çıkarıldı; Tilda İnşaat + MİA Park Ocean logoları, site ve telefon büyüdü.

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
    bant_y, bant_h = 262, 420
    mh = 170; mw = mh * 4764 / 3288                       # MİA logosu
    th = 50; tw = th * tilda_oran                          # Tilda logosu
    ara = 20
    kx, ky, kw, kh = 26, 792, 576, 440                     # logo paneli
    ox, oy, ow, oh = 618, 590, 440, 300                    # otel kartı
    pas = lambda w, h, c: f"polygon({c}px 0,{w - c}px 0,{w}px {c}px,{w}px {h - c}px,{w - c}px {h}px,{c}px {h}px,0 {h - c}px,0 {c}px)"
    dw, dh, dc = 640, 262, 30                              # tarih paneli (köşeleri pahlı)
    yamuk = lambda e: f"polygon({e}% 0,100% 0,{100 - e}% 100%,0 100%)"
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Fr; src: url("{f('Fraunces-700.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: Ms; src: url("{f('Montserrat-var.ttf')}"); font-weight: 100 900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{px(1080)}; height:{px(1350)}; position:relative; overflow:hidden; font-family:Ms,sans-serif; color:#fff;
       background:radial-gradient(90% 55% at 50% 8%,#22408a 0%,#14306f 30%,{zemin} 66%,#060f28 100%); }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.altin {{ background:{ALTIN_G}; -webkit-background-clip:text; background-clip:text; color:transparent; }}
.cizgi {{ height:{px(1.6)}; background:linear-gradient(90deg,rgba(226,189,110,0),{ALTIN} 50%,rgba(226,189,110,0)); }}
.isik {{ position:absolute; border-radius:50%; pointer-events:none; }}
</style></head><body>
<!-- Başlık -->
<div class="a" style="left:0;top:{px(28)};width:{px(1080)};text-align:center">
  <div class="tek" style="font-family:Fr;font-weight:700;font-size:{px(60)};line-height:1.06;letter-spacing:-.005em;text-shadow:0 {px(4)} {px(18)} rgba(0,0,0,.35)">Gayrimenkul Dünyası</div>
  <div class="tek altin" style="font-family:Fr;font-weight:700;font-style:italic;font-size:{px(60)};line-height:1.14;transform:skewX(-8deg);display:inline-block">İstanbul'da Buluşuyor.</div>
  <div style="position:relative;margin:{px(12)} auto 0;width:{px(340)};height:{px(12)}">
    <div class="cizgi" style="position:absolute;left:0;right:0;top:{px(5)}"></div>
    <div class="isik" style="left:{px(110)};top:{px(-14)};width:{px(120)};height:{px(40)};background:radial-gradient(closest-side,rgba(255,236,180,.95),rgba(255,214,130,.35) 45%,rgba(255,214,130,0))"></div></div>
  <div style="margin-top:{px(10)};display:flex;align-items:center;justify-content:center;gap:{px(22)}">
    <span class="cizgi" style="width:{px(110)}"></span>
    <span class="tek" style="font-size:{px(26)};font-weight:500;line-height:1.25;letter-spacing:.01em">3. Global Lüks Gayrimenkul Projeleri ve Zirvesi</span>
    <span class="cizgi" style="width:{px(110)}"></span>
  </div>
</div>
<!-- İstanbul silüeti (küçültülmüş bant) -->
<img class="a" src="file://{y['siluet']}" style="left:0;top:{px(bant_y)};width:{px(1080)};height:{px(bant_h)};object-fit:cover;
     -webkit-mask-image:linear-gradient(180deg,transparent 0,#000 22%,#000 82%,transparent 100%);mask-image:linear-gradient(180deg,transparent 0,#000 22%,#000 82%,transparent 100%)">
<!-- Tarih: pahlı köşeli, altın çerçeveli panel -->
<div class="a" style="left:{px(540 - dw / 2)};top:{px(bant_y - 16)};width:{px(dw)};height:{px(dh)};filter:drop-shadow(0 0 {px(14)} rgba(226,189,110,.45)) drop-shadow(0 {px(14)} {px(26)} rgba(0,0,0,.5))">
  <div style="position:absolute;inset:0;clip-path:{pas(dw * s, dh * s, dc * s)};background:linear-gradient(135deg,#fff1c0,#d9ab55 35%,#8f6620 55%,#f3d58e 75%,#b98a35)"></div>
  <div style="position:absolute;inset:{px(3)};clip-path:{pas((dw - 6) * s, (dh - 6) * s, (dc - 2) * s)};background:linear-gradient(165deg,#1a3477 0%,#10245c 45%,#0a1942 100%)"></div>
  <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center">
    <div class="tek altin" style="font-family:Fr;font-weight:700;font-size:{px(134)};line-height:.92">16–17</div>
    <div class="tek" style="margin-top:{px(8)};font-family:Fr;font-weight:700;font-size:{px(56)};letter-spacing:.12em;padding-left:.12em;line-height:1">ARALIK <span class="altin">2026</span></div></div>
</div>
<!-- altın şerit kavis (silüetle alt bölümü ayırır) -->
<svg class="a" style="left:0;top:{px(600)};width:{px(1080)};height:{px(750)}" viewBox="0 0 1080 750" preserveAspectRatio="none">
  <defs><linearGradient id="s1" x1="0" x2="1"><stop offset="0" stop-color="#8f6620"/><stop offset=".3" stop-color="#f6dc9a"/><stop offset=".55" stop-color="#c9973f"/>
  <stop offset=".8" stop-color="#f3d58e"/><stop offset="1" stop-color="#a77826"/></linearGradient>
  <linearGradient id="dz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1d4a"/><stop offset=".55" stop-color="#0b1840"/>
  <stop offset="1" stop-color="#070f2b"/></linearGradient></defs>
  <path d="M-10 210 C 220 120, 520 92, 1090 58 L 1090 750 L -10 750 Z" fill="url(#dz)"/>
  <path d="M-10 210 C 220 120, 520 92, 1090 58" fill="none" stroke="url(#s1)" stroke-width="6"/>
  <path d="M-10 226 C 240 140, 540 112, 1090 80" fill="none" stroke="url(#s1)" stroke-width="1.6" opacity=".6"/>
</svg>
<!-- arka plan ışıkları -->
<div class="isik" style="left:{px(-160)};top:{px(820)};width:{px(700)};height:{px(520)};background:radial-gradient(closest-side,rgba(64,112,210,.28),rgba(64,112,210,0))"></div>
<div class="isik" style="left:{px(560)};top:{px(980)};width:{px(700)};height:{px(500)};background:radial-gradient(closest-side,rgba(226,189,110,.12),rgba(226,189,110,0))"></div>
<!-- Otel: eğik altın çerçeveli kart -->
<div class="a" style="left:{px(ox)};top:{px(oy)};width:{px(ow)};height:{px(oh)};filter:drop-shadow(0 {px(18)} {px(30)} rgba(0,0,0,.55))">
  <div style="position:absolute;inset:0;clip-path:{yamuk(9)};background:linear-gradient(135deg,#fff1c0,#d9ab55 40%,#9a6d22 60%,#f3d58e)"></div>
  <div style="position:absolute;inset:{px(4)};clip-path:{yamuk(9)};overflow:hidden">
    <img src="file://{y['otel']}" style="width:100%;height:100%;object-fit:cover;object-position:50% 60%;display:block"></div></div>
<div class="a" style="left:{px(ox + 14)};top:{px((oy + oh + ky + kh - 110) / 2 - 40)};width:{px(ow)};display:flex;align-items:center;gap:{px(16)}">
  {PIN.format(w=36 * s, h=48 * s)}
  <div style="font-size:{px(32)};font-weight:600;line-height:1.16">WOW Hotel İstanbul<br>Convention Center</div></div>
<div class="a" style="left:{px(ox + 14)};top:{px(ky + kh - 110)};width:{px(ow - 34)};height:{px(110)};border-radius:{px(22)};
     background:linear-gradient(135deg,#fff1c0 0%,#e7c374 30%,#c9973f 62%,#f0cf86 100%);box-shadow:0 {px(12)} {px(28)} rgba(0,0,0,.45),inset 0 {px(2)} 0 rgba(255,255,255,.6);
     display:flex;align-items:center;justify-content:center;gap:{px(18)};color:#0b1a44">
  <span class="tek" style="font-size:{px(23)};font-weight:800;letter-spacing:.24em">STAND</span>
  <span class="tek" style="font-size:{px(66)};font-weight:800;letter-spacing:.01em">B2</span></div>
<!-- Logo paneli: cam efekti, altın kenar -->
<div class="a" style="left:{px(kx)};top:{px(ky)};width:{px(kw)};height:{px(kh)};border-radius:{px(30)};
     background:linear-gradient(160deg,rgba(255,255,255,.10) 0%,rgba(255,255,255,.035) 45%,rgba(255,255,255,.02) 100%);
     border:{px(1.6)} solid rgba(226,189,110,.65);box-shadow:0 {px(24)} {px(50)} rgba(0,0,0,.45),inset 0 {px(1.5)} 0 rgba(255,255,255,.18)"></div>
<div class="a" style="left:{px(kx)};top:{px(ky + 30)};width:{px(kw)};display:flex;align-items:center;justify-content:center;gap:{px(16)}">
  <span class="cizgi" style="width:{px(60)}"></span><span class="tek" style="font-size:{px(19)};font-weight:700;letter-spacing:.3em;padding-left:.3em;color:{ALTIN}">STANDIMIZA BEKLİYORUZ</span>
  <span class="cizgi" style="width:{px(60)}"></span></div>
<div class="a" style="left:{px(kx + (kw - (tw + 2 * ara + 2 + mw)) / 2)};top:{px(ky + 72)};height:{px(mh)};display:flex;align-items:center;gap:{px(ara)}">
  <img src="file://{y['tilda']}" style="height:{px(th)};display:block">
  <span style="width:{px(2)};height:{px(mh * .72)};background:linear-gradient(180deg,rgba(226,189,110,0),{ALTIN} 22%,{ALTIN} 78%,rgba(226,189,110,0))"></span>
  <img src="{mia}" style="height:{px(mh)};display:block;filter:drop-shadow(0 {px(4)} {px(14)} rgba(0,0,0,.35))"></div>
<div class="a cizgi" style="left:{px(kx + 90)};top:{px(ky + 72 + mh + 22)};width:{px(kw - 180)}"></div>
<div class="a tek" style="left:{px(kx)};top:{px(ky + 72 + mh + 44)};width:{px(kw)};text-align:center;font-size:{px(38)};font-weight:600;letter-spacing:.01em;line-height:1">miaparkocean.com</div>
<div class="a" style="left:{px(kx)};top:{px(ky + 72 + mh + 98)};width:{px(kw)};display:flex;align-items:center;justify-content:center;gap:{px(14)}">
  {TEL.format(s=48 * s, r=ALTIN)}<span class="tek altin" style="font-size:{px(70)};font-weight:800;letter-spacing:.03em;line-height:1">444 10 58</span></div>
<!-- Alt altın kavisler -->
<svg class="a" style="left:0;top:{px(1236)};width:{px(1080)};height:{px(114)}" viewBox="0 0 1080 114" preserveAspectRatio="none">
  <defs><linearGradient id="k" x1="0" x2="1"><stop offset="0" stop-color="#e2bd6e" stop-opacity="0"/><stop offset=".25" stop-color="#e2bd6e"/>
  <stop offset=".75" stop-color="#f3d58e"/><stop offset="1" stop-color="#e2bd6e" stop-opacity="0"/></linearGradient></defs>
  <path d="M-20 104 C 300 20, 760 20, 1100 84" fill="none" stroke="url(#k)" stroke-width="3"/>
  <path d="M-20 116 C 320 44, 740 44, 1100 104" fill="none" stroke="url(#k)" stroke-width="1.3" opacity=".55"/>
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
