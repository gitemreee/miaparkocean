#!/usr/bin/env python3
"""
Fuar standı giydirme tasarımları (3×3 m hazır stant; fuar firmasının gönderdiği ölçüler, ref/fuar-standi/stand.jpg):

  Arka duvar ve iki yan duvar: 3'er panel, her panel 94,5 × 240 cm  → duvar 283,5 × 240 cm
  Alınlık yazısı: 150 × 40 cm        Karşılama bankosu ön yüzü: 95 × 85 cm

Dört tasarım (A–D), her biri fiyatlı ve fiyatsız. Her yüzey gerçek ölçüde kurulur (1 CSS pikseli = 1 mm).
Çıktılar (baski/fuar-standi/): her tasarım için stand fotoğrafına giydirilmiş görünüm + açılım.
Bu aşama tasarım seçimi içindir; seçilen tasarımın baskı dosyaları ayrıca üretilir.

    TMPDIR=<geçici klasör> python3.13 scripts/build-fuar-standi.py            # dört tasarımın önizleme sayfaları
    TMPDIR=<geçici klasör> python3.13 scripts/build-fuar-standi.py baski A B  # seçilen tasarımların baskı PDF'leri (panel panel)
"""

import importlib.util
import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b60", os.path.join(KOK, "build-brosur-60x26.py"))
b60 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b60)

ROOT, K60, K80 = b60.ROOT, b60.KAYNAK, b60.K80
OUT = os.path.join(ROOT, "baski", "fuar-standi")
DERIN, PETROL, OKYANUS, AQUA, BUZ, KREM = b60.DERIN, b60.PETROL, b60.OKYANUS, b60.AQUA, b60.BUZ, b60.KREM
YUZEY_G, METAL, BANT = b60.YUZEY_G, b60.METAL, b60.BANT
IKON = b60.IKON
DW, DH, PW = 2835, 2400, 945          # duvar ve panel (mm)
AW, AH = 1500, 400                    # alınlık
BW_, BH_ = 950, 850                   # banko

FIYAT = {"1+0": ("699.000", "29.900"), "1+1": ("999.000", "39.900"), "2+1": ("2.000.000", "50.000")}
YOKLAR = ["Banka yok", "Faiz yok", "Kefil yok", "Ara ödeme yok"]

KAYNAKLAR = dict(
    pano=os.path.join(K60, "panorama-7k.jpg"), kapak=os.path.join(K60, "kapak-gunduz-4k.png"), lok=os.path.join(K60, "lokasyon-4k.png"),
    teras=os.path.join(K60, "yasam-teras.jpg"), balkon=os.path.join(K60, "musteri-balkon-4k.png"), havuz=os.path.join(K60, "kapali-havuz.jpg"),
    avlu=os.path.join(ROOT, "film-source", "higgsfield-kare", "04-avlu.jpg"), sus=os.path.join(ROOT, "film-source", "higgsfield-kare", "25-sus-havuzu.jpg"),
    yol=os.path.join(ROOT, "film-source", "higgsfield-kare", "26-yuruyus-yolu.jpg"),
    f10a=os.path.join(K60, "musteri-1-0-a-2k.png"), f10b=os.path.join(K60, "musteri-1-0-b-2k.png"),
    f11a=os.path.join(ROOT, "public", "images", "ic-mekan", "05-1plus1-salon.webp"), f11b=os.path.join(ROOT, "public", "images", "ic-mekan", "06-1plus1-yatak-odasi.webp"),
    kesit=os.path.join(ROOT, "public", "images", "unit-2plus1-cutaway.webp"), loft=os.path.join(ROOT, "public", "images", "unit-2plus1-a.webp"),
)
ONB = os.path.join(tempfile.gettempdir(), "fuar-standi-onbellek")
LOGO = b60.LOGO
LOGO_BEYAZ = b60.LOGO_BEYAZ
LOGO_ORAN = 706 / 1016
BEYAZ_ORAN = 3288 / 4764
TILDA_BEYAZ = b60.TILDA_BEYAZ
TILDA = "file://" + os.path.join(ROOT, "public", "brand", "logo-tilda.png")
QR = "file://" + os.path.join(K60, "qr-whatsapp.svg")
WA = b60.WA_BEYAZ

BIRIM = [
    dict(tip="1+0", ad="DAİRE", net="23", brut="28", plan="plan-1-0-m.png", foto="f10a", foto2="f10b",
         maddeler=[("koltuk", "Yaşam alanı"), ("mutfak", "Amerikan mutfak"), ("banyo", "Banyo"), ("balkon", "Balkon")]),
    dict(tip="1+1", ad="DAİRE", net="36", brut="50", plan="plan-1-1-m.png", foto="f11a", foto2="f11b",
         maddeler=[("koltuk", "Salon"), ("yatak", "Yatak odası"), ("mutfak", "Amerikan mutfak"), ("balkon", "Balkon")]),
    dict(tip="2+1", ad="BAHÇE DUBLEKS", net="75", brut="100", plan=None, foto="loft",
         maddeler=[("koltuk", "Salon"), ("yatak", "2 yatak odası"), ("mutfak", "Amerikan mutfak"), ("filiz", "Geniş bahçe")]),
]
YAKIN = [("yol", "D-100 Karayolu", "1 dk"), ("dalga", "İzmit Sahili", "2 dk"), ("canta", "41 Burda · Outlet", "2 dk"), ("bina", "Şehir Merkezi", "5 dk"),
         ("hastane", "Şehir Hastanesi", "5 dk"), ("araba", "TEM Otoyolu", "5 dk"), ("canta", "Symbol AVM", "7 dk"), ("okul", "Kocaeli Üniversitesi", "10 dk")]
OLANAK = [("damla", "Yarı olimpik kapalı havuz"), ("spor", "Fitness salonu"), ("alev", "Sauna ve Türk hamamı"), ("agac", "Çocuk oyun parkı"),
          ("dalga", "Süs havuzları"), ("otopark", "Kapalı otopark"), ("kilit", "7/24 güvenlik")]


BASKI_MODU = False


def g(ad, en=3200):
    """Kaynak görsel: tasarım aşamasında küçültülmüş kopya (hızlı render), baskıda tam çözünürlük."""
    if BASKI_MODU:
        en = 10000
    os.makedirs(ONB, exist_ok=True)
    hedef = os.path.join(ONB, f"{ad}-{en}.jpg")
    if not os.path.exists(hedef):
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(KAYNAKLAR[ad]).convert("RGB")
        if BASKI_MODU and ad == "pano":                           # duvara giren orta bölge; fazlası PDF'i şişirmesin
            w = round(im.height * DW / DH)
            im = im.crop(((im.width - w) // 2, 0, (im.width - w) // 2 + w, im.height))
        if max(im.size) > en:
            im.thumbnail((en, en), Image.LANCZOS)
        im.save(hedef, quality=93 if BASKI_MODU else 90, subsampling=0 if BASKI_MODU else 2)
    return "file://" + hedef


F = b60.b.FONT
CSS = f"""
@font-face {{ font-family: Mn; src: url("file://{F('Manrope-400.ttf')}"); font-weight: 400; }}
@font-face {{ font-family: Mn; src: url("file://{F('Manrope-600.ttf')}"); font-weight: 600; }}
@font-face {{ font-family: Mn; src: url("file://{F('Manrope-700.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: Fr; src: url("file://{F('Fraunces-600.ttf')}"); font-weight: 600; }}
@font-face {{ font-family: Fr; src: url("file://{F('Fraunces-700.ttf')}"); font-weight: 700; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ font-family:Mn,sans-serif; color:{PETROL}; -webkit-font-smoothing:antialiased; }}
.y {{ position:relative; overflow:hidden; }}
.a {{ position:absolute; }}
.tek {{ white-space:nowrap; }}
.fr {{ font-family:Fr,serif; font-weight:700; letter-spacing:-.01em; }}
.ust {{ font-weight:700; letter-spacing:.24em; text-transform:uppercase; }}
"""


def ikon(ad, s, renk=PETROL, k=1.6):
    return (f'<svg viewBox="0 0 24 24" style="width:{s}px;height:{s}px;flex:none" fill="none" stroke="{renk}" stroke-width="{k}" '
            f'stroke-linecap="round" stroke-linejoin="round">{IKON[ad]}</svg>')


def tik(s, zemin, cizgi):
    return (f'<svg viewBox="0 0 24 24" style="width:{s}px;height:{s}px;flex:none"><circle cx="12" cy="12" r="12" fill="{zemin}"/>'
            f'<path d="M6.5 12.5l3.6 3.6L17.5 8.7" fill="none" stroke="{cizgi}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def foto(src, x, y, w, h, pos="50% 50%", r=0, ek=""):
    return (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px;overflow:hidden;{ek}">'
            f'<img src="{src}" style="width:100%;height:100%;object-fit:cover;object-position:{pos};display:block"></div>')


def yuzey(w, h, ic, zemin="#fff"):
    return f'<div class="y" style="width:{w}px;height:{h}px;background:{zemin}">{ic}</div>'


def cipler(net, brut, koyu=False, boy=1.0):
    c = lambda et, v, dolu: (f'<div style="padding:{14 * boy}px {26 * boy}px {12 * boy}px;border-radius:{16 * boy}px;'
                             + (f"background:{BUZ if koyu else PETROL};color:{DERIN if koyu else '#fff'}" if dolu
                                else f"border:3px solid {AQUA};color:{'#fff' if koyu else PETROL}")
                             + f';white-space:nowrap"><span style="font-size:{26 * boy}px;font-weight:700;letter-spacing:.12em;opacity:.9">{et}</span> '
                               f'<span style="font-size:{50 * boy}px;font-weight:700">{v} m²</span></div>')
    return f'<div style="display:flex;gap:{16 * boy}px">{c("NET", net, True)}{c("BRÜT", brut, False)}</div>'


def fiyat_kutusu(x, y, w, tip, koyu=False):
    p, t = FIYAT[tip]
    h = lambda et, d: (f'<div><div class="tek" style="font-size:28px;font-weight:700;letter-spacing:.2em;color:{PETROL if koyu else AQUA}">{et}</div>'
                       f'<div class="tek" style="margin-top:8px;font-size:{74 if len(d) < 9 else 62}px;font-weight:700;line-height:1;color:{DERIN if koyu else "#fff"}">{d}'
                       f'<span style="font-size:36px;margin-left:10px">TL</span></div></div>')
    return (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:200px;border-radius:26px;background:{BUZ if koyu else YUZEY_G};display:flex;align-items:center;'
            f'justify-content:space-between;padding:0 40px;box-shadow:0 14px 36px rgba(4,40,58,.25)">' + h("PEŞİNAT", p)
            + f'<span style="width:3px;height:110px;background:rgba(146,209,223,.55)"></span>' + h("AYLIK · 60 AY", t) + '</div>')


def liste(x, y, w, maddeler, renk="#1f4553", ik_renk=OKYANUS, boy=46):
    return (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;display:grid;grid-template-columns:1fr 1fr;gap:{boy * .5}px 20px">'
            + "".join(f'<div class="tek" style="display:flex;align-items:center;gap:16px;font-size:{boy}px;font-weight:600;color:{renk}">{ikon(ik, boy * 1.15, ik_renk, 1.7)}{t}</div>'
                      for ik, t in maddeler) + '</div>')


# ------------------------------------------------------------------ DUVARLAR ----
def duvar_daireler(fiyat, koyu=False, ust_foto=False, baslik="Daire Tipleri"):
    """Üç panel = üç daire tipi. ust_foto: fotoğraf panelin tepesinde boydan boya (arka duvar için)."""
    yazi, alt = ("#fff", AQUA) if koyu else (PETROL, OKYANUS)
    s = ""
    if not ust_foto:
        s += (f'<div class="a" style="left:70px;top:84px"><div class="ust tek" style="font-size:36px;color:{alt}">MİA Park Ocean</div>'
              f'<div class="fr tek" style="margin-top:8px;font-size:128px;line-height:1;color:{yazi}">{baslik}</div></div>')
    for i, c in enumerate(BIRIM):
        x, w = i * PW + 60, PW - 120
        y = 0
        if ust_foto:
            s += foto(g(c["foto"]), i * PW + (4 if i else 0), 0, PW - (4 if i else 0) - (4 if i < 2 else 0), 800, "50% 55%")
            y = 860
        else:
            y = 330
        s += (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;display:flex;align-items:flex-end;justify-content:space-between;padding-bottom:22px;border-bottom:4px solid {AQUA}">'
              f'<div><div class="fr tek" style="font-size:200px;line-height:.86;color:{yazi}">{c["tip"]}</div>'
              f'<div class="ust tek" style="margin-top:14px;font-size:{38 if len(c["ad"]) < 8 else 31}px;letter-spacing:.14em;color:{yazi}">{c["ad"]}</div></div>'
              + cipler(c["net"], c["brut"], koyu, .82 if len(c["ad"]) < 8 else .68) + '</div>')
        y += 290
        if fiyat:
            s += fiyat_kutusu(x, y, w, c["tip"], koyu)
            y += 236
        kalan = DH - y - 330                                       # fotoğraf + plan için kalan yükseklik (altta liste)
        if ust_foto:
            if c.get("foto2"):                                     # plan + altında ikinci iç mekân fotoğrafı
                ph = 520
                s += _plan(c, x, y, w, ph, koyu) + foto(g(c["foto2"]), x, y + ph + 30, w, kalan - ph - 30, "50% 50%", 26)
            else:
                s += _plan(c, x, y, w, kalan, koyu)
            y += kalan + 30
        else:
            fh = int(kalan * .5) - 20
            s += foto(g(c["foto"]), x, y, w, fh, "50% 55%", 26)
            y += fh + 30
            ph = kalan - fh - 30
            s += _plan(c, x, y, w, ph, koyu)
            y += ph + 30
        s += liste(x, y, w, c["maddeler"], "#fff" if koyu else "#1f4553", AQUA if koyu else OKYANUS)
    zemin = YUZEY_G if koyu else f"linear-gradient(180deg,#fff 0,{KREM} 100%)"
    return yuzey(DW, DH, s, zemin)


def _plan(c, x, y, w, h, koyu):
    if c["plan"]:
        kart = f"background:#fff;border-radius:26px;" if koyu else ""
        return (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{kart}"><img src="file://{os.path.join(K80, c["plan"])}" '
                f'style="width:100%;height:100%;object-fit:contain;display:block"></div>')
    return foto(g("kesit"), x, y, w, h, "50% 50%", 26)


def duvar_panorama(fiyat):
    """Projenin karşıdan görünümü duvar boyunca; gökyüzünde logo, yanlarda birer bilgi kartı."""
    kart = "border-radius:40px;background:rgba(255,255,255,.95);box-shadow:0 18px 50px rgba(4,40,58,.35)"
    if fiyat:
        sol = (f'<div class="ust tek" style="font-size:30px;color:{OKYANUS}">Kampanya</div>'
               f'<div class="tek" style="margin-top:14px;font-size:66px;font-weight:700;line-height:1;color:{PETROL}">60 AY SABİT TAKSİT</div>'
               f'<div class="tek" style="margin-top:18px;font-size:42px;font-weight:600;color:#1f4553">699.000 TL\'den başlayan peşinat</div>'
               f'<div style="margin-top:26px;display:grid;grid-template-columns:1fr 1fr;gap:14px 10px">'
               + "".join(f'<div class="tek" style="display:flex;align-items:center;gap:14px;font-size:38px;font-weight:700;color:{PETROL}">{tik(42, PETROL, "#fff")}{t}</div>' for t in YOKLAR)
               + '</div>')
    else:
        sol = (f'<div class="ust tek" style="font-size:30px;color:{OKYANUS}">İzmit · MİA Bölgesi</div>'
               f'<div class="fr" style="margin-top:14px;font-size:104px;line-height:1.04;color:{PETROL}">Modern yaşam,<br>doğru yatırım.</div>'
               f'<div style="margin-top:26px;font-size:40px;font-weight:700;line-height:1.35;color:#1f4553">4 Blok · Zemin + 7 Kat<br>1+0 · 1+1 · 2+1 Bahçe Dubleks</div>')
    sag = (f'<div class="ust tek" style="font-size:30px;color:{OKYANUS}">Bilgi ve Randevu</div>'
           f'<div class="tek" style="margin-top:12px;display:flex;align-items:center;gap:18px">{ikon("tel", 72, PETROL, 2.2)}'
           f'<span style="font-size:108px;font-weight:700;line-height:1;color:{PETROL}">444 10 58</span></div>'
           f'<div style="margin-top:26px;display:flex;align-items:center;gap:26px"><img src="{QR}" style="width:176px;height:176px">'
           f'<div><div class="tek" style="font-size:35px;font-weight:700;color:#1f4553">WhatsApp 0540 028 00 41</div>'
           f'<div class="tek" style="margin-top:10px;font-size:35px;font-weight:700;color:#1f4553">@miaparkocean</div>'
           f'<div class="tek" style="margin-top:10px;font-size:35px;font-weight:700;color:{OKYANUS}">miaparkocean.com</div></div></div>')
    lw = 700
    s = (f'<img class="a" src="{g("pano", 6000)}" style="left:0;top:0;width:100%;height:100%;object-fit:cover;object-position:50% 50%">'
         f'<div class="a" style="left:{DW / 2 - 760}px;top:-220px;width:1520px;height:1100px;background:radial-gradient(ellipse closest-side,rgba(255,255,255,.95) 0,'
         f'rgba(255,255,255,.85) 40%,rgba(255,255,255,.4) 68%,rgba(255,255,255,0) 100%)"></div>'
         f'<img class="a" src="{LOGO}" style="left:{DW / 2 - lw / 2}px;top:110px;width:{lw}px">'
         f'<div class="a tek" style="left:{PW}px;top:{140 + lw * LOGO_ORAN}px;width:{PW}px;text-align:center;font-size:38px;font-weight:700;letter-spacing:.2em;padding-left:.2em;color:{PETROL}">'
         f'İZMİT\'İN YENİ YAŞAM MERKEZİ</div>'
         f'<div class="a" style="left:80px;top:230px;width:{PW - 150}px;padding:50px 54px;{kart}">{sol}</div>'
         f'<div class="a" style="left:{2 * PW + 70}px;top:230px;width:{PW - 150}px;padding:50px 54px;{kart}">{sag}</div>'
         f'<div class="a" style="left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,rgba({BANT},0) 80%,rgba({BANT},.5) 92%,rgba({BANT},.9) 100%)"></div>')
    return yuzey(DW, DH, s, DERIN)


def duvar_lokasyon(fiyat):
    """İlk iki panel: körfez görünümü + mesafeler. Üçüncü panel: ödeme planı (fiyatlı) ya da sosyal yaşam (fiyatsız)."""
    hx, hy, hw, hh = 60, 330, 2 * PW - 120, 1180
    px, py = b60.LOK_PIN[0] * hw, b60.LOK_PIN[1] * hh
    et = "".join(f'<div class="a tek" style="left:{fx * hw - 300:.0f}px;top:{fy * hh - 30:.0f}px;width:600px;text-align:center;font-size:{boy * 5.4:.0f}px;font-weight:{kal};'
                 f'letter-spacing:{ara};color:#fff;{"font-style:italic;" if kal == 600 else ""}text-shadow:0 0 18px rgba(4,40,58,.95),0 0 8px rgba(4,40,58,.95)">{ad}</div>'
                 for ad, fx, fy, boy, kal, ara in b60.LOK_ETIKET)
    for ad, fx, fy, taraf in b60.LOK_NOKTA:
        x, y = fx * hw, fy * hh
        yer = f"right:{hw - x + 26:.0f}px" if taraf == "sol" else f"left:{x + 26:.0f}px"
        uzun = len(ad) > 20
        ad = ad.replace("Kocaeli Meslek ", "Kocaeli Meslek<br>") if uzun else ad
        et += (f'<div class="a" style="left:{x - 13:.0f}px;top:{y - 13:.0f}px;width:26px;height:26px;border-radius:50%;background:#fff;border:6px solid {PETROL}"></div>'
               f'<div class="a tek" style="top:{y - (54 if uzun else 30):.0f}px;{yer};line-height:1.2;padding:10px 22px 9px;border-radius:14px;background:rgba(255,255,255,.95);color:{PETROL};font-size:40px;font-weight:700;'
               f'box-shadow:0 6px 18px rgba(0,0,0,.4)">{ad}</div>')
    # Logo balonu: ucu projenin konumunda; gövdesi panel birleşiminin (x = 945) sağında kalsın diye sağa yatık.
    R, lg = 175, 258                                             # sağındaki Derince Limanı etiketine değmeyecek kadar
    bx = max(px, PW - hx + R + 24)                               # balon merkezi (harita kutusuna göre)
    by = py - 380
    sekil = lambda ek, renk: (f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{R + ek}" fill="{renk}"/>'
                              f'<path d="M{px:.0f},{py + ek * 1.6:.0f} L{bx - R * .78 - ek:.0f},{by + R * .64:.0f} L{bx + R * .2 + ek:.0f},{by + R * .99 + ek:.0f} Z" fill="{renk}" '
                              f'stroke="{renk}" stroke-width="{ek * 2}" stroke-linejoin="round"/>')
    igne = (f'<svg class="a" style="left:0;top:0;width:{hw}px;height:{hh}px;overflow:visible;filter:drop-shadow(0 14px 24px rgba(0,0,0,.5))" viewBox="0 0 {hw} {hh}">'
            + sekil(11, PETROL) + sekil(0, "#fff") + '</svg>'
            f'<img class="a" src="{LOGO}" style="left:{bx - lg / 2:.0f}px;top:{by - lg * LOGO_ORAN / 2 + 4:.0f}px;width:{lg}px">'
            f'<div class="a" style="left:{px - 11:.0f}px;top:{py - 11:.0f}px;width:22px;height:22px;border-radius:50%;background:{PETROL};border:5px solid #fff"></div>')
    kutu = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;text-align:center">'
                   f'<div style="width:130px;height:130px;border-radius:50%;background:#fff;border:3px solid {AQUA};display:flex;align-items:center;justify-content:center;'
                   f'box-shadow:0 8px 20px rgba(4,40,58,.14)">{ikon(ik, 72, PETROL, 1.5)}</div>'
                   f'<div class="tek" style="margin-top:18px;font-size:40px;font-weight:600;color:#1f4553">{ad}</div>'
                   f'<div class="tek" style="margin-top:2px;font-size:78px;font-weight:700;color:{PETROL}">{sure}</div></div>' for ik, ad, sure in YAKIN)
    s = (f'<div class="a" style="left:70px;top:84px"><div class="ust tek" style="font-size:36px;color:{OKYANUS}">Konum</div>'
         f'<div class="fr tek" style="margin-top:8px;font-size:150px;line-height:1;color:{PETROL}">Lokasyon</div></div>'
         + foto(g("lok"), hx, hy, hw, hh, "50% 50%", 30, "box-shadow:0 14px 40px rgba(4,40,58,.3)")
         + f'<div class="a" style="left:{hx}px;top:{hy}px;width:{hw}px;height:{hh}px">{et}{igne}</div>'
         f'<div class="a" style="left:{hx}px;top:{hy + hh + 70}px;width:{hw}px;display:grid;grid-template-columns:repeat(4,1fr);row-gap:50px">{kutu}</div>')
    x3, w3 = 2 * PW + 60, PW - 120
    if fiyat:
        satir = ""
        for i, c in enumerate(BIRIM):
            p, t = FIYAT[c["tip"]]
            satir += (f'<div style="padding:44px 0;{"border-top:3px solid rgba(146,209,223,.7);" if i else ""}display:flex;align-items:center;justify-content:space-between">'
                      f'<div><div class="fr tek" style="font-size:150px;line-height:.9;color:{PETROL}">{c["tip"]}</div>'
                      f'<div class="ust tek" style="margin-top:10px;font-size:28px;letter-spacing:.14em;color:{PETROL}">{c["ad"]}</div></div>'
                      f'<div style="text-align:right"><div class="tek" style="font-size:26px;font-weight:700;letter-spacing:.2em;color:{OKYANUS}">PEŞİNAT</div>'
                      f'<div class="tek" style="font-size:{70 if len(p) < 9 else 58}px;font-weight:700;line-height:1.1;color:{PETROL}">{p} <span style="font-size:34px">TL</span></div>'
                      f'<div class="tek" style="margin-top:10px;font-size:26px;font-weight:700;letter-spacing:.2em;color:{OKYANUS}">AYLIK TAKSİT</div>'
                      f'<div class="tek" style="font-size:70px;font-weight:700;line-height:1.1;color:{PETROL}">{t} <span style="font-size:34px">TL</span></div></div></div>')
        yok = "".join(f'<div class="tek" style="display:flex;align-items:center;gap:16px;font-size:44px;font-weight:700;color:#fff">{tik(50, AQUA, DERIN)}{t}</div>' for t in YOKLAR)
        s += (f'<div class="a" style="left:{x3}px;top:84px"><div class="ust tek" style="font-size:36px;color:{OKYANUS}">Ödeme Planı</div>'
              f'<div class="fr" style="margin-top:8px;font-size:118px;line-height:1.02;color:{PETROL}">60 ay sabit<br>taksit</div></div>'
              f'<div class="a" style="left:{x3}px;top:430px;width:{w3}px">{satir}</div>'
              f'<div class="a" style="left:{x3}px;top:1500px;width:{w3}px;border-radius:30px;background:{YUZEY_G};padding:50px 50px 46px;display:grid;gap:26px">{yok}</div>')
    else:
        ol = "".join(f'<div class="tek" style="display:flex;align-items:center;gap:22px;font-size:48px;font-weight:700;color:{PETROL}">{ikon(ik, 66, OKYANUS, 1.6)}{t}</div>' for ik, t in OLANAK)
        s += (f'<div class="a" style="left:{x3}px;top:84px"><div class="ust tek" style="font-size:36px;color:{OKYANUS}">Sosyal Yaşam</div>'
              f'<div class="fr" style="margin-top:8px;font-size:118px;line-height:1.02;color:{PETROL}">Her gün<br>tatil konforu</div></div>'
              + foto(g("havuz"), x3, 430, w3, 560, "50% 55%", 30)
              + f'<div class="a" style="left:{x3}px;top:1050px;width:{w3}px;display:grid;gap:30px">{ol}</div>')
    return yuzey(DW, DH, s, f"linear-gradient(180deg,#fff 0,{KREM} 100%)")


def duvar_mozaik():
    """Üç panel = üç boy fotoğraf (avlu, süs havuzu, yürüyüş yolu); üstte başlık, ortada etiketler."""
    kareler = [("avlu", "Peyzajlı Avlu", "50% 60%"), ("sus", "Süs Havuzları", "50% 55%"), ("yol", "Yürüyüş Yolları", "50% 60%")]
    s = ""
    for i, (ad, et, pos) in enumerate(kareler):
        s += (foto(g(ad), i * PW + (5 if i else 0), 0, PW - (5 if i else 0) - (5 if i < 2 else 0), DH, pos)
              + f'<div class="a tek" style="left:{i * PW + 80}px;top:1430px;padding:22px 44px 20px;border-radius:99px;background:rgba(255,255,255,.95);font-size:58px;font-weight:700;'
                f'color:{PETROL};box-shadow:0 10px 30px rgba(4,40,58,.35)">{et}</div>')
    s += (f'<div class="a" style="left:0;top:0;width:100%;height:100%;background:linear-gradient(180deg,rgba({BANT},.82) 0,rgba({BANT},.45) 14%,rgba({BANT},0) 30%,rgba({BANT},0) 78%,'
          f'rgba({BANT},.85) 100%)"></div>'
          f'<div class="a" style="left:80px;top:84px"><div class="ust tek" style="font-size:36px;color:{AQUA}">Sosyal Yaşam</div>'
          f'<div class="fr tek" style="margin-top:8px;font-size:100px;line-height:1;color:#fff">Yaşam Alanları</div></div>')
    return yuzey(DW, DH, s, DERIN)


def duvar_koyu_logo(fiyat):
    """Koyu petrol zemin: ortada büyük beyaz logo ve bilgiler, iki yanda boy fotoğraf."""
    cx, cw = PW + 60, PW - 120
    lw = 500
    if fiyat:
        orta = f'<div class="tek" style="font-size:72px;font-weight:700;letter-spacing:.04em;color:{AQUA}">60 AY SABİT TAKSİT</div>'
        for c in BIRIM:
            p, t = FIYAT[c["tip"]]
            orta += (f'<div style="margin-top:24px;padding-top:24px;border-top:3px solid rgba(146,209,223,.4);display:flex;align-items:center;justify-content:space-between">'
                     f'<div class="fr tek" style="font-size:110px;line-height:.9;color:#fff">{c["tip"]}</div>'
                     f'<div style="text-align:right"><div class="tek" style="font-size:56px;font-weight:700;color:#fff">{p} TL <span style="font-size:32px;color:{AQUA}">peşinat</span></div>'
                     f'<div class="tek" style="font-size:56px;font-weight:700;color:#fff">{t} TL <span style="font-size:32px;color:{AQUA}">/ ay</span></div></div></div>')
    else:
        satirlar = ["4 Blok · Zemin + 7 Kat", "1+0 · 1+1 · 2+1 Bahçe Dubleks", "Kapalı Havuz · Fitness · Sauna", "Sahile 2 dk · D-100'e 1 dk"]
        orta = f'<div class="fr" style="font-size:96px;line-height:1.04;color:#fff">Modern yaşam,<br>doğru yatırım.</div>'
        orta += "".join(f'<div class="tek" style="margin-top:24px;padding-top:24px;border-top:3px solid rgba(146,209,223,.4);font-size:48px;font-weight:700;color:#fff">{t}</div>' for t in satirlar)
    s = (foto(g("kapak"), 70, 150, PW - 130, 1780, "50% 52%", 40, "box-shadow:0 20px 60px rgba(0,0,0,.4)")
         + foto(g("teras"), 2 * PW + 60, 150, PW - 130, 1780, "68% 50%", 40, "box-shadow:0 20px 60px rgba(0,0,0,.4)")
         + f'<img class="a" src="{LOGO_BEYAZ}" style="left:{DW / 2 - lw / 2}px;top:110px;width:{lw}px">'
         f'<div class="a tek" style="left:{PW}px;top:{140 + lw * BEYAZ_ORAN}px;width:{PW}px;text-align:center;font-size:36px;font-weight:700;letter-spacing:.2em;padding-left:.2em;color:{AQUA}">'
         f'İZMİT\'İN YENİ YAŞAM MERKEZİ</div>'
         f'<div class="a" style="left:{cx}px;top:590px;width:{cw}px">{orta}</div>'
         f'<div class="a" style="left:{PW}px;top:1290px;width:{PW}px;display:flex;flex-direction:column;align-items:center;color:#fff">'
         f'<div class="tek" style="display:flex;align-items:center;gap:20px">{ikon("tel", 74, AQUA, 2.2)}<span style="font-size:120px;font-weight:700;line-height:1">444 10 58</span></div>'
         f'<div class="tek" style="margin-top:12px;font-size:40px;font-weight:700;color:{AQUA}">miaparkocean.com</div></div>')
    return yuzey(DW, DH, s, YUZEY_G)


def duvar_kampanya(fiyat):
    """Sol iki panel: projenin gündüz fotoğrafı. Sağ panel: koyu petrol zeminde büyük başlık."""
    x3, w3 = 2 * PW + 70, PW - 140
    lw = 520
    if fiyat:
        metin = (f'<div class="fr tek" style="font-size:262px;line-height:.86;color:#fff">60 AY</div>'
                 f'<div class="tek" style="margin-top:22px;font-size:92px;font-weight:700;letter-spacing:.1em;color:{AQUA}">SABİT TAKSİT</div>'
                 f'<div style="margin:44px 0 40px;width:200px;height:5px;background:{METAL}"></div>'
                 f'<div style="font-size:66px;font-weight:700;line-height:1.18;color:#fff">699.000 TL\'den<br>başlayan peşinat</div>'
                 f'<div style="margin-top:48px;display:grid;gap:24px">'
                 + "".join(f'<div class="tek" style="display:flex;align-items:center;gap:18px;font-size:48px;font-weight:700;color:#fff">{tik(54, AQUA, DERIN)}{t}</div>' for t in YOKLAR) + '</div>')
    else:
        metin = (f'<div class="fr" style="font-size:158px;line-height:1.02;color:#fff">Modern<br>yaşam,<br>doğru<br>yatırım.</div>'
                 f'<div style="margin:44px 0 40px;width:200px;height:5px;background:{METAL}"></div>'
                 f'<div style="display:grid;gap:26px">'
                 + "".join(f'<div class="tek" style="display:flex;align-items:center;gap:18px;font-size:46px;font-weight:700;color:#fff">{tik(52, AQUA, DERIN)}{t}</div>'
                           for t in ("4 Blok · Zemin + 7 Kat", "1+0 · 1+1 · 2+1 Dubleks", "Kapalı havuz ve wellness", "Sahile 2 dakika")) + '</div>')
    s = (foto(g("kapak"), 0, 0, 2 * PW + 60, DH, "50% 56%")
         + f'<div class="a" style="left:{2 * PW - 260}px;top:0;width:330px;height:100%;background:linear-gradient(90deg,rgba(4,40,58,0) 0,rgba(6,64,90,.9) 78%,#06405a 100%)"></div>'
         f'<div class="a" style="left:{2 * PW + 60}px;top:0;width:{PW - 60}px;height:100%;background:linear-gradient(170deg,#06405a 0,#095678 55%,#0b4a66 100%)"></div>'
         f'<img class="a" src="{LOGO_BEYAZ}" style="left:{x3}px;top:120px;width:{lw}px">'
         f'<div class="a" style="left:{x3}px;top:{620 if fiyat else 600}px;width:{w3}px">{metin}</div>'
         f'<div class="a tek" style="left:{x3}px;top:1900px;display:flex;align-items:center;gap:20px;color:#fff">{ikon("tel", 78, AQUA, 2.2)}'
         f'<span style="font-size:124px;font-weight:700;line-height:1">444 10 58</span></div>')
    return yuzey(DW, DH, s, DERIN)


# ------------------------------------------------------------- ALINLIK, BANKO ----
def alinlik(koyu):
    lh = 330
    logo, oran, renk, alt = (LOGO_BEYAZ, BEYAZ_ORAN, "#fff", AQUA) if koyu else (LOGO, LOGO_ORAN, PETROL, OKYANUS)
    lw = lh / oran
    yan = lambda et, d, hiza: (f'<div style="flex:1;text-align:{hiza}"><div class="ust tek" style="font-size:26px;color:{alt}">{et}</div>'
                               f'<div class="tek" style="margin-top:6px;font-size:{76 if len(d) < 10 else 50}px;font-weight:700;line-height:1.05;color:{renk}">{d}</div></div>')
    s = (f'<div class="a" style="left:70px;top:0;width:{AW - 140}px;height:{AH}px;display:flex;align-items:center;gap:40px">'
         + yan("Bilgi Hattı", "444 10 58", "left") + f'<img src="{logo}" style="width:{lw:.0f}px;flex:none">' + yan("İzmit · MİA Bölgesi", "miaparkocean.com", "right") + '</div>')
    return yuzey(AW, AH, s, YUZEY_G if koyu else f"linear-gradient(180deg,#fff 0,{KREM} 100%)")


def banko(koyu):
    logo, oran, renk, alt = (LOGO_BEYAZ, BEYAZ_ORAN, "#fff", AQUA) if koyu else (LOGO, LOGO_ORAN, PETROL, OKYANUS)
    lw = 520
    qr = (f'<div style="padding:12px;border-radius:18px;background:#fff;{"" if koyu else "border:3px solid " + AQUA}"><img src="{QR}" style="display:block;width:150px;height:150px"></div>')
    s = (f'<img class="a" src="{logo}" style="left:{(BW_ - lw) / 2}px;top:60px;width:{lw}px">'
         f'<div class="a" style="left:{(BW_ - 180) / 2}px;top:{92 + lw * oran:.0f}px;width:180px;height:5px;background:{METAL}"></div>'
         f'<div class="a tek" style="left:0;top:{124 + lw * oran:.0f}px;width:{BW_}px;display:flex;align-items:center;justify-content:center;gap:18px;color:{renk}">{ikon("tel", 64, alt, 2.2)}'
         f'<span style="font-size:104px;font-weight:700;line-height:1">444 10 58</span></div>'
         f'<div class="a" style="left:80px;top:640px;width:{BW_ - 160}px;display:flex;align-items:center;gap:30px">{qr}'
         f'<div><div class="ust tek" style="font-size:24px;color:{alt}">WhatsApp\'tan yazın</div>'
         f'<div class="tek" style="margin-top:8px;font-size:52px;font-weight:700;color:{renk}">0540 028 00 41</div>'
         f'<div class="tek" style="margin-top:4px;font-size:36px;font-weight:700;color:{alt}">miaparkocean.com</div></div></div>')
    return yuzey(BW_, BH_, s, YUZEY_G if koyu else f"linear-gradient(180deg,#fff 0,{KREM} 100%)")


# ------------------------------------------------------------------ TASARIMLAR ----
TASARIM = {
    "A": dict(ad="Panorama", ozet="Arka duvar boydan boya proje görseli; solda daire tipleri, sağda lokasyon",
              sol=lambda f: duvar_daireler(f), arka=duvar_panorama, sag=duvar_lokasyon, alinlik=False, banko=True),
    "B": dict(ad="Koyu Petrol", ozet="Koyu zemin, ortada büyük logo; solda yaşam alanları, sağda daire tipleri",
              sol=lambda f: duvar_mozaik(), arka=duvar_koyu_logo, sag=lambda f: duvar_daireler(f, koyu=True), alinlik=True, banko=False),
    "C": dict(ad="Üç Daire", ozet="Arka duvarın her paneli bir daire tipi; solda proje görseli, sağda lokasyon",
              sol=duvar_panorama, arka=lambda f: duvar_daireler(f, ust_foto=True), sag=duvar_lokasyon, alinlik=False, banko=True),
    "D": dict(ad="Büyük Başlık", ozet="Arka duvarda proje fotoğrafı ve dev başlık; solda daire tipleri, sağda yaşam alanları",
              sol=lambda f: duvar_daireler(f), arka=duvar_kampanya, sag=lambda f: duvar_mozaik(), alinlik=True, banko=False),
}

RENDER_JS = r"""
const fs = require("fs");
const { chromium } = require("playwright");
(async () => {
  const isler = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const t = await chromium.launch();
  for (const is of isler) {
    const c = await t.newContext({ viewport: { width: is.w, height: is.h }, deviceScaleFactor: 1 });
    const s = await c.newPage();
    await s.goto("file://" + is.html);
    await s.evaluate(() => document.fonts.ready);
    await s.waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth > 0));
    await s.screenshot({ path: is.png });
    await c.close();
  }
  await t.close();
})();
"""

# Stand fotoğrafındaki yüzeylerin köşeleri (1600×900 fotoğrafta; sol üst, sağ üst, sağ alt, sol alt)
KOSE = dict(
    arka=[(566, 313), (981, 313), (981, 655), (566, 655)],
    sol=[(431, 233), (566, 313), (566, 655), (431, 771)],
    sag=[(981, 313), (1087, 233), (1087, 771), (981, 655)],
    alinlik=[(585, 229), (931, 229), (931, 309), (585, 309)],
    banko=[(644, 561), (864, 561), (864, 770), (644, 770)],
)


def _katsayi(hedef, kaynak):
    """PIL perspektif dönüşümü katsayıları: hedef (çıktı) köşeleri → kaynak köşeleri."""
    A, B = [], []
    for (x, y), (u, v) in zip(hedef, kaynak):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def giydir(yuzeyler, olcek=2):
    """Yüzey görsellerini stand fotoğrafının üzerine perspektifle oturtur."""
    stand = Image.open(os.path.join(ROOT, "ref", "fuar-standi", "stand.jpg")).convert("RGB")
    stand = stand.resize((stand.width * olcek, stand.height * olcek), Image.LANCZOS)
    for ad in ("arka", "sol", "sag", "alinlik", "banko"):
        im = yuzeyler[ad].convert("RGB")
        if ad in ("sol", "sag"):                                  # yan duvarlar biraz gölgede
            im = Image.eval(im, lambda v: int(v * .93))
        k = [(x * olcek, y * olcek) for x, y in KOSE[ad]]
        w, h = im.size
        kat = _katsayi(k, [(0, 0), (w, 0), (w, h), (0, h)])
        katman = im.transform(stand.size, Image.PERSPECTIVE, kat, Image.BICUBIC)
        maske = Image.new("L", stand.size, 0)
        ImageDraw.Draw(maske).polygon(k, fill=255)
        stand.paste(katman, (0, 0), maske)
    return stand


def pafta(kod, t, fiyat, yuzeyler):
    """Bir tasarımın sunum sayfası: üstte stand üzerinde görünüm, altta açılım (sol | arka | sağ, alınlık, banko)."""
    W = 2400
    mock = giydir(yuzeyler).crop((716, 340, 2320, 1640))          # standın çevresi
    mock = mock.resize((W, round(mock.height * W / mock.width)), Image.LANCZOS)
    bosluk, bas = 24, 150
    dw = (W - 4 * bosluk) // 3
    dh = round(dw * DH / DW)
    kh = 250
    sayfa = Image.new("RGB", (W, bas + mock.height + bosluk + 60 + dh + bosluk + 60 + kh + bosluk), "#f2f9fb")
    c = ImageDraw.Draw(sayfa)
    fb = ImageFont.truetype(F("Fraunces-700.ttf"), 64)
    fk = ImageFont.truetype(F("Manrope-600.ttf"), 30)
    fe = ImageFont.truetype(F("Manrope-700.ttf"), 26)
    c.text((bosluk, 22), f"Tasarım {kod} · {t['ad']} · {'Fiyatlı' if fiyat else 'Fiyatsız'}", font=fb, fill=PETROL)
    c.text((bosluk, 100), t["ozet"], font=fk, fill="#29505f")
    sayfa.paste(mock, (0, bas))
    y = bas + mock.height + bosluk
    for i, (ad, et) in enumerate((("sol", "SOL DUVAR · 283,5 × 240 cm"), ("arka", "ARKA DUVAR · 283,5 × 240 cm"), ("sag", "SAĞ DUVAR · 283,5 × 240 cm"))):
        x = bosluk + i * (dw + bosluk)
        c.text((x, y + 12), et, font=fe, fill=OKYANUS)
        k = yuzeyler[ad].convert("RGB").resize((dw, dh), Image.LANCZOS)
        cz = ImageDraw.Draw(k)
        for j in (1, 2):                                          # panel birleşim yerleri
            cz.line([(dw * j / 3, 0), (dw * j / 3, dh)], fill=(210, 222, 228), width=2)
        sayfa.paste(k, (x, y + 60))
    y += 60 + dh + bosluk
    aw = round(kh * AW / AH)
    c.text((bosluk, y + 12), "ALINLIK · 150 × 40 cm", font=fe, fill=OKYANUS)
    sayfa.paste(yuzeyler["alinlik"].convert("RGB").resize((aw, kh), Image.LANCZOS), (bosluk, y + 60))
    bw = round(kh * BW_ / BH_)
    c.text((bosluk * 2 + aw, y + 12), "BANKO · 95 × 85 cm", font=fe, fill=OKYANUS)
    sayfa.paste(yuzeyler["banko"].convert("RGB").resize((bw, kh), Image.LANCZOS), (bosluk * 2 + aw, y + 60))
    return sayfa


PDF_JS = r"""
const fs = require("fs");
const { chromium } = require("playwright");
(async () => {
  const isler = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const t = await chromium.launch();
  for (const is of isler) {
    const s = await t.newPage();
    await s.goto("file://" + is.html);
    await s.evaluate(() => document.fonts.ready);
    await s.waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth > 0));
    await s.pdf({ path: is.pdf, preferCSSPageSize: true, printBackground: true });
    await s.close();
  }
  await t.close();
})();
"""


def baski(kodlar):
    """Seçilen tasarımların baskı PDF'leri, gerçek ölçüde (1:1). Duvarlar panel panel: her duvar 3 sayfa, sayfa = 94,5 × 240 cm.
    Yazılar ve şekiller vektör. Taşma payı yok (paneller profillerin arasına takılır).
    .pg'deki contain:strict şart: yoksa Chromium, kırpılan duvarı taşma sayıp sayfayı 2/3'e küçültüyor."""
    global BASKI_MODU
    BASKI_MODU = True
    mm = 96 / 25.4                                               # tasarımda 1 px = 1 mm
    gec = tempfile.mkdtemp(prefix="fuar-baski-")
    isler = []
    for kod in kodlar:
        t = TASARIM[kod]
        for fiyat in (True, False):
            ad = f"{kod}-{'fiyatli' if fiyat else 'fiyatsiz'}"
            klasor = os.path.join(OUT, "baski", ad)
            os.makedirs(klasor, exist_ok=True)
            yz = [("sol-duvar-3-panel", t["sol"](fiyat), PW, DH, 3), ("arka-duvar-3-panel", t["arka"](fiyat), PW, DH, 3), ("sag-duvar-3-panel", t["sag"](fiyat), PW, DH, 3),
                  ("alinlik-150x40", alinlik(t["alinlik"]), AW, AH, 1), ("banko-95x85", banko(t["banko"]), BW_, BH_, 1)]
            for y_ad, govde, w, h, n in yz:
                sayfalar = "".join(f'<div class="pg"><div style="position:absolute;left:{-i * w}mm;top:0"><div style="zoom:{mm}">{govde}</div></div></div>' for i in range(n))
                html = os.path.join(gec, f"{ad}-{y_ad}.html")
                open(html, "w", encoding="utf-8").write(
                    f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}@page {{ size:{w}mm {h}mm; margin:0; }}'
                    f'html,body {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }}'
                    f'.pg {{ contain:strict; position:relative; width:{w}mm; height:{h}mm; overflow:hidden; page-break-after:always; }} .pg:last-child {{ page-break-after:auto; }}'
                    f'</style></head><body>{sayfalar}</body></html>')
                isler.append(dict(html=html, pdf=os.path.join(klasor, f"MIA-stand-{ad}-{y_ad}.pdf")))
    js, jp = os.path.join(gec, "pdf.cjs"), os.path.join(gec, "isler.json")
    open(js, "w").write(PDF_JS)
    json.dump(isler, open(jp, "w"))
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, jp], check=True, env={**os.environ, "NODE_PATH": npm})
    for is_ in isler:
        print("  →", os.path.relpath(is_["pdf"], ROOT), f"{os.path.getsize(is_['pdf']) / 1048576:.1f} MB")


def main():
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "baski":             # python3.13 scripts/build-fuar-standi.py baski A B
        return baski(sys.argv[2:])
    os.makedirs(OUT, exist_ok=True)
    gec = tempfile.mkdtemp(prefix="fuar-")
    isler, plan = [], {}
    for kod, t in TASARIM.items():
        for fiyat in (True, False):
            ad = f"{kod}-{'fiyatli' if fiyat else 'fiyatsiz'}"
            yz = dict(sol=(t["sol"](fiyat), DW, DH), arka=(t["arka"](fiyat), DW, DH), sag=(t["sag"](fiyat), DW, DH),
                      alinlik=(alinlik(t["alinlik"]), AW, AH), banko=(banko(t["banko"]), BW_, BH_))
            plan[ad] = (kod, t, fiyat, {})
            for y_ad, (govde, w, h) in yz.items():
                html = os.path.join(gec, f"{ad}-{y_ad}.html")
                open(html, "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{govde}</body></html>')
                png = os.path.join(gec, f"{ad}-{y_ad}.png")
                isler.append(dict(html=html, png=png, w=w, h=h))
                plan[ad][3][y_ad] = png
    js, jp = os.path.join(gec, "render.cjs"), os.path.join(gec, "isler.json")
    open(js, "w").write(RENDER_JS)
    json.dump(isler, open(jp, "w"))
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, jp], check=True, env={**os.environ, "NODE_PATH": npm})
    for ad, (kod, t, fiyat, yollar) in plan.items():
        yuzeyler = {k: Image.open(v) for k, v in yollar.items()}
        pafta(kod, t, fiyat, yuzeyler).save(os.path.join(OUT, f"tasarim-{ad}.jpg"), quality=88)
        print("  →", os.path.relpath(os.path.join(OUT, f"tasarim-{ad}.jpg"), ROOT))


if __name__ == "__main__":
    main()
