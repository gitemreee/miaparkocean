#!/usr/bin/env python3
"""
4 panelli broşür, 61×26 cm (her panel 152,5×260 mm), çift yüz: müşterinin Canva tasarımının
(Ocean_Dis_Yuz_Yeni_Baski, 610×260 mm) marka kimliğine çekilmiş, yüksek çözünürlüklü yeniden kurulumu.

Panel sırası ve içerik Canva'daki gibi:
  DIŞ YÜZ (sayfa 1): Proje Detayları | Yaşam Alanları | ÖN KAPAK | Lokasyon
  İÇ YÜZ  (sayfa 2): 1+0 ve 1+1 Daire | proje görseli (iki panel boyunca) | 2+1 Bahçe Dubleks

Baskı PDF'i: 616×266 mm (her kenarda 3 mm taşma). Kırımlar taşmalı sayfada x = 155,5 / 308 / 460,5 mm.
Renkler: petrol paleti (altın, düz turkuaz, pembe yok). Yazılar: Fraunces + Manrope. Logo: asıl metalik logo
(açık zeminde) ve markanın beyaz vektör logosu (koyu zeminde). Dalga: public/brand/wave.png.

    SSL_CERT_FILE=/root/.ccr/ca-bundle.crt python3.13 scripts/build-brosur-61x26.py
"""

import importlib.util
import json
import math
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageFilter

KOK = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b80", os.path.join(KOK, "build-brosur-akordiyon-80x30.py"))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
rd, eski = b.rd, b.eski

ROOT = b.ROOT
OUT = os.path.join(ROOT, "baski", "brosur-61x26")
KAYNAK = os.path.join(OUT, "kaynak")
K80 = b.KAYNAK
DERIN, PETROL, OKYANUS, AQUA, BUZ, KREM = b.DERIN, b.PETROL, b.OKYANUS, b.AQUA, b.BUZ, b.KREM
DERIN_G, YUZEY_G, METAL = b.DERIN_G, b.YUZEY_G, b.METAL
LOGO = b.LOGO                                                    # metalik (açık zemin)
LOGO_BEYAZ = b.V("mia-beyaz.svg")                                 # koyu zemin
TILDA_BEYAZ = "file://" + os.path.join(ROOT, "public", "brand", "logo-tilda-beyaz.png")
DALGA = b.DALGA
DALGA_ORAN = 446 / 2332

TASMA, PANEL, BOY, N = 3, 152.5, 260, 4
GEN = N * PANEL + 2 * TASMA          # 616
YUK = BOY + 2 * TASMA                # 266
KIRIM = [TASMA + i * PANEL for i in (1, 2, 3)]
X = lambda panel, x=0.0: TASMA + panel * PANEL + x

IKON = dict(b.IKON)
IKON.update({
    "tren": '<rect x="4" y="3" width="16" height="13" rx="3"/><path d="M4 10h16M12 3v7"/><path d="m8 16-2 5M16 16l2 5M7.2 19h9.6"/>',
    "hastane": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M12 8v8M8 12h8"/>',
    "canta": '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/>',
    "okul": '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/><path d="M22 10v6"/>',
    "ucak": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    "kilit": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/><circle cx="12" cy="16" r="1.2"/>',
    "cetvel": '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.4 2.4 0 0 1 0-3.4l2.6-2.6a2.4 2.4 0 0 1 3.4 0z"/><path d="m14.5 12.5 2-2M11.5 9.5l2-2M8.5 6.5l2-2M17.5 15.5l2-2"/>',
    "bloklar": '<rect x="3" y="7" width="7" height="14" rx="1"/><rect x="14" y="3" width="7" height="18" rx="1"/><path d="M6 11h1M6 15h1M17 7h1M17 11h1M17 15h1"/>',
    "anahtar": '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/>',
})


def ikon(ad, s=6, renk=PETROL, kalinlik=1.6):
    return (f'<svg viewBox="0 0 24 24" style="width:{s}mm;height:{s}mm;flex:none" fill="none" stroke="{renk}" '
            f'stroke-width="{kalinlik}" stroke-linecap="round" stroke-linejoin="round">{IKON[ad]}</svg>')


CSS = b.CSS.replace(f"size: {b.GEN}mm {b.YUK}mm", f"size: {GEN}mm {YUK}mm").replace(f"width:{b.GEN}mm; height:{b.YUK}mm", f"width:{GEN}mm; height:{YUK}mm")
CSS += f"""
.kilavuz {{ position:absolute; top:0; bottom:0; width:0; border-left:.4mm dashed #e1262f; z-index:50; }}
.kilavuz-kirp {{ position:absolute; left:{TASMA}mm; top:{TASMA}mm; width:{N * PANEL}mm; height:{BOY}mm; outline:.35mm solid #18a558; z-index:50; }}
.etiket {{ position:absolute; top:{TASMA + 1.5}mm; z-index:51; background:#e1262f; color:#fff; font-size:7pt; font-weight:700; padding:.8mm 2mm; border-radius:1mm; }}
.foto {{ position:absolute; overflow:hidden; border-radius:2.4mm; box-shadow:0 .8mm 2.4mm rgba(4,40,58,.18); }}
.foto img {{ width:100%; height:100%; object-fit:cover; display:block; }}
"""

src = lambda yol: "file://" + yol
kay = lambda ad: src(os.path.join(KAYNAK, ad))


def foto(x, y, w, h, ad, konum="50% 50%", ek=""):
    return f'<div class="foto" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm;{ek}"><img src="{kay(ad)}" style="object-position:{konum}"></div>'


def baslik(panel, ust, yazi, y=12, renk=PETROL, ust_renk=OKYANUS, hiza="left", genislik=None):
    w = genislik or PANEL - 24
    return (f'<div class="a" style="left:{X(panel, 12)}mm;top:{y}mm;width:{w}mm;text-align:{hiza}">'
            f'<div class="ust tek" style="font-size:7pt;color:{ust_renk}">{ust}</div>'
            f'<div class="fr tek" style="margin-top:1.4mm;font-size:21pt;line-height:1.05;color:{renk}">{yazi}</div></div>')


def acik_zemin(panel_bas, panel_son):
    sol = 0 if panel_bas == 0 else X(panel_bas)
    sag = GEN if panel_son == N else X(panel_son)
    return f'<div class="a" style="left:{sol}mm;top:0;width:{sag - sol}mm;height:{YUK}mm;background:linear-gradient(180deg,#fff 0,{KREM} 100%)"></div>'


def dalga(panel, ayna=False):
    """Panelin altına markanın dalga görseli (taşmaya kadar)."""
    sol = 0 if panel == 0 else X(panel) - 4
    sag = GEN if panel == N - 1 else X(panel + 1) + 4
    w = sag - sol + 10
    h = w * DALGA_ORAN
    return (f'<div class="a" style="left:{sol}mm;top:{YUK - h + 3}mm;width:{sag - sol}mm;height:{h}mm;overflow:hidden">'
            f'<img src="{DALGA}" style="position:absolute;left:-5mm;top:0;width:{w}mm;{"transform:scaleX(-1)" if ayna else ""}"></div>')


# ---------------------------------------------------------------- DIŞ YÜZ ----
DETAY = [
    ("detay-balkon.jpg", "50% 45%", "Geniş Balkonlar", "Açık havada dinlenmek ve manzaranın tadını çıkarmak için geniş balkonlar."),
    ("detay-cephe.jpg", "50% 35%", "Modern Cephe Tasarımı", "Akıcı cephe çizgileri, cam korkuluklar ve ahşap detaylarla güçlü bir mimari kimlik."),
    ("detay-aydinlatma.jpg", "50% 55%", "Mimari Aydınlatma", "LED ışık çizgileri ve özel peyzaj aydınlatmalarıyla gece de etkileyici bir atmosfer."),
    ("detay-ic-mekan.jpg", "50% 50%", "Fonksiyonel İç Mekânlar", "Yüksek tavanlı loft konsepti, açık mutfak ve özenle tasarlanmış yaşam alanları."),
    ("detay-havuz.jpg", "50% 55%", "Kapalı Havuz ve Wellness", "Özenle tasarlanmış bir dinlenme alanı: yüzme havuzu, fitness, sauna ve Türk hamamı."),
]


def dis_detaylar():
    h, ara, y0 = 36.5, 3.6, 33
    s = baslik(0, "MİA Park Ocean", "Proje Detayları")
    for i, (ad, konum, t, d) in enumerate(DETAY):
        y = y0 + i * (h + ara)
        s += (foto(X(0, 12), y, 62, h, ad, konum)
              + f'<div class="a" style="left:{X(0, 79)}mm;top:{y}mm;width:{PANEL - 91}mm;height:{h}mm;display:flex;flex-direction:column;justify-content:center">'
                f'<div style="width:7mm;height:.5mm;background:{AQUA};margin-bottom:2.2mm"></div>'
                f'<div style="font-size:9.6pt;font-weight:700;line-height:1.2;color:{PETROL}">{t}</div>'
                f'<div style="margin-top:1.6mm;font-size:7.6pt;font-weight:400;line-height:1.45;color:#29505f">{d}</div></div>')
    return s


def dis_yasam():
    return (baslik(1, "Sosyal Yaşam", "Yaşam Alanları")
            + foto(X(1, 12), 33, PANEL - 24, 112, "yasam-avlu.jpg", "50% 62%")
            + f'<div class="a" style="left:{X(1, 12)}mm;top:152mm;width:{PANEL - 24}mm">'
              f'<div class="fr" style="font-size:15pt;line-height:1.15;color:{PETROL}">Aile yaşamının ayrıcalığı</div>'
              f'<div style="margin-top:2.6mm;font-size:8.4pt;font-weight:400;line-height:1.55;color:#29505f">'
              f'MİA PARK OCEAN; modern mimarisi, yeşil alanları ve sosyal yaşam alanlarıyla ailenizle birlikte güvenli ve huzurlu bir yaşam sunar.</div></div>'
            + foto(X(1, 12), 178, PANEL - 24, 52, "yasam-havuz.jpg", "50% 60%"))


def dis_kapak():
    x = KIRIM[1]
    w = KIRIM[2] - x
    lw = 84
    ozel = [("bloklar", "4 Blok", "Zemin + 7 Kat"), ("anahtar", "1+0 · 1+1 · 2+1", "Bahçeli Dubleks"), ("agac", "Peyzajlı Avlu", "Yaşam Alanları")]
    oz = "".join(f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;text-align:center">'
                 f'<div style="width:12mm;height:12mm;border-radius:50%;border:.3mm solid rgba(146,209,223,.75);display:flex;align-items:center;justify-content:center">{ikon(ik, 6.4, "#fff", 1.4)}</div>'
                 f'<div class="tek" style="margin-top:2.2mm;font-size:9.4pt;font-weight:700;color:#fff">{a}</div>'
                 f'<div class="tek" style="margin-top:.6mm;font-size:7.6pt;font-weight:500;color:{AQUA}">{bb}</div></div>' for ik, a, bb in ozel)
    return (f'<div class="a" style="left:{x}mm;top:0;width:{w}mm;height:{YUK}mm;overflow:hidden;background:{DERIN}">'
            f'<img src="{kay("kapak.jpg")}" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;object-position:50% 60%">'
            f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,40,58,.94) 0,rgba(4,40,58,.78) 20%,rgba(4,40,58,.15) 40%,rgba(4,40,58,0) 50%,'
            f'rgba(4,40,58,0) 58%,rgba(4,40,58,.72) 72%,rgba(4,40,58,.96) 84%,{DERIN} 100%)"></div></div>'
            f'<img class="a" src="{LOGO_BEYAZ}" style="left:{x + (w - lw) / 2}mm;top:16mm;width:{lw}mm">'
            f'<div class="a tek" style="left:{x}mm;top:{24 + lw * 3288 / 4764}mm;width:{w}mm;text-align:center;font-size:9.6pt;font-weight:600;letter-spacing:.3em;padding-left:.3em;color:#fff">'
            f'İZMİT\'İN YENİ YAŞAM MERKEZİ</div>'
            f'<div class="a" style="left:{x + 10}mm;top:200mm;width:{w - 20}mm;display:flex">{oz}</div>'
            f'<div class="a" style="left:{x + (w - 26) / 2}mm;top:232mm;width:26mm;height:.4mm;background:{METAL}"></div>'
            f'<div class="a" style="left:{x}mm;top:237mm;width:{w}mm;display:flex;justify-content:center;align-items:center;gap:3mm">'
            f'<span class="tek" style="font-size:5.8pt;font-weight:700;letter-spacing:.2em;color:{AQUA}">MÜTEAHHİT</span>'
            f'<img src="{TILDA_BEYAZ}" style="height:9mm"></div>')


YAKIN = [("bina", "İzmit Merkez", "5 dk"), ("pin", "Gölcük Merkez", "10 dk"), ("tren", "Tren Garı", "10 dk"), ("yol", "D-100", "5 dk"),
         ("hastane", "Hastane", "6 dk"), ("canta", "Alışveriş", "5 dk"), ("okul", "Okullar", "5 dk"), ("ucak", "Sabiha Gökçen", "45 dk")]
HARITA = dict(x=X(3, 12), y=36, w=PANEL - 24, h=112, z=13,
              merkez=(40.7300, 29.8900))                  # İzmit ve Gölcük birlikte görünsün
ETIKET = [("İzmit", 40.7655, 29.9230), ("Gölcük", 40.7170, 29.8230), ("İzmit Körfezi", 40.7380, 29.8350)]


def harita_uret(yol):
    """Lokasyon paneli haritası: uydu görüntüsü, marka petrol tonlarına çekilmiş."""
    z = HARITA["z"]
    dpi_px = 300 / 25.4
    w, h = round(HARITA["w"] * dpi_px), round(HARITA["h"] * dpi_px)
    cx, cy = rd.mpx(*HARITA["merkez"], z)
    olcek = 1.0                                       # karodaki 1 px = baskıda 1 px (300 dpi)
    # 13. seviyede 1 px ≈ 14,8 m; 132 mm × 300 dpi ≈ 1560 px ≈ 23 km genişlik
    x0, y0 = cx - w / 2 * olcek, cy - h / 2 * olcek
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int((x0 + w * olcek) // 256), int((y0 + h * olcek) // 256)
    os.makedirs(rd.ONBELLEK, exist_ok=True)
    isler = [(rd.UYDU.format(z=z, x=x, y=y), os.path.join(rd.ONBELLEK, f"{z}-{x}-{y}.jpg")) for x in range(tx0, tx1 + 1) for y in range(ty0, ty1 + 1)]
    with ThreadPoolExecutor(12) as havuz:
        list(havuz.map(lambda a: rd._indir(*a), isler))
    im = Image.new("RGB", (round(w * olcek), round(h * olcek)))
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            im.paste(Image.open(os.path.join(rd.ONBELLEK, f"{z}-{x}-{y}.jpg")).convert("RGB"), (round(x * 256 - x0), round(y * 256 - y0)))
    im = im.resize((w * 2, h * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    g = np.asarray(im.convert("L"), np.float32) / 255
    g = np.clip((g - .05) / .6, 0, 1) ** .8
    duraklar = np.array([[4, 40, 58], [9, 86, 120], [44, 148, 180], [200, 236, 242]], np.float32)
    t = g * 3
    i = np.clip(t.astype(int), 0, 2)
    f = (t - i)[..., None]
    renk = duraklar[i] * (1 - f) + duraklar[i + 1] * f
    Image.fromarray(renk.astype(np.uint8)).save(yol, quality=92)


def harita_konum(lat, lon):
    """Enlem/boylam → harita kutusu içi mm."""
    z = HARITA["z"]
    px, py = rd.mpx(lat, lon, z)
    cx, cy = rd.mpx(*HARITA["merkez"], z)
    k = 300 / 25.4                                     # mm başına px
    return HARITA["w"] / 2 + (px - cx) / k, HARITA["h"] / 2 + (py - cy) / k


def dis_lokasyon():
    hx, hy, hw, hh = HARITA["x"], HARITA["y"], HARITA["w"], HARITA["h"]
    px, py = harita_konum(rd.LAT, rd.LON)
    et = "".join(f'<div class="a tek" style="left:{x - 20:.1f}mm;top:{y - 2.5:.1f}mm;width:40mm;text-align:center;font-size:{8.6 if "Körfez" not in ad else 7}pt;'
                 f'font-weight:{700 if "Körfez" not in ad else 600};letter-spacing:{".14em" if "Körfez" not in ad else ".24em"};color:#fff;'
                 f'text-shadow:0 0 1.4mm rgba(4,40,58,.95),0 0 .6mm rgba(4,40,58,.9);{"font-style:italic;" if "Körfez" in ad else ""}">{ad.upper() if "Körfez" not in ad else ad}</div>'
                 for ad, la, lo in ETIKET for x, y in [harita_konum(la, lo)])
    lg = 30
    rozet = (f'<div class="a" style="left:{px - 2.6:.1f}mm;top:{py - 2.6:.1f}mm;width:5.2mm;height:5.2mm;border-radius:50%;background:{PETROL};border:1mm solid #fff;'
             f'box-shadow:0 0 0 .8mm rgba(4,40,58,.55)"></div>'
             f'<div class="a" style="left:{px - lg / 2 - 3:.1f}mm;top:{py + 6.5:.1f}mm">'
             f'<div style="position:relative;padding:2.6mm 3mm 2.2mm;border-radius:2.6mm;background:#fff;border:.35mm solid {AQUA};box-shadow:0 1.6mm 4mm rgba(0,0,0,.45)">'
             f'<img src="{LOGO}" style="display:block;width:{lg}mm"></div>'
             f'<div style="position:absolute;left:{lg / 2 + 3 - 2.1:.1f}mm;top:-1.9mm;width:4.2mm;height:4.2mm;background:#fff;border-left:.35mm solid {AQUA};'
             f'border-top:.35mm solid {AQUA};transform:rotate(45deg)"></div></div>')
    harita = (f'<div class="a" style="left:{hx}mm;top:{hy}mm;width:{hw}mm;height:{hh}mm;border-radius:3mm;overflow:hidden;box-shadow:0 1.2mm 3.6mm rgba(4,40,58,.3)">'
              f'<img src="{kay("harita.jpg")}" style="width:100%;height:100%;display:block">'
              f'<div style="position:absolute;left:0;top:0;width:{hw}mm;height:{hh}mm">{et}{rozet}</div>'
              f'<div class="tek" style="position:absolute;right:2mm;bottom:1.4mm;font-size:4.6pt;color:rgba(255,255,255,.75)">Uydu: Copernicus Sentinel-2 · EOX, CC BY 4.0</div></div>')
    kutu = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;text-align:center">'
                   f'<div style="width:11.5mm;height:11.5mm;border-radius:50%;background:#fff;border:.3mm solid {AQUA};display:flex;align-items:center;justify-content:center;'
                   f'box-shadow:0 .6mm 1.8mm rgba(4,40,58,.14)">{ikon(ik, 6, PETROL, 1.5)}</div>'
                   f'<div class="tek" style="margin-top:1.8mm;font-size:7.4pt;font-weight:600;color:#29505f">{ad}</div>'
                   f'<div class="tek" style="margin-top:.4mm;font-size:10.5pt;font-weight:700;color:{PETROL}">{sure}</div></div>' for ik, ad, sure in YAKIN)
    return (baslik(3, "Konum", "Lokasyon")
            + f'<div class="a" style="right:{GEN - X(4) + 12}mm;top:13mm;text-align:right">'
              f'<div style="display:flex;align-items:center;justify-content:flex-end;gap:1.8mm">{ikon("tel", 4.6, PETROL, 2)}'
              f'<span class="tek" style="font-size:15pt;font-weight:700;color:{PETROL}">444 10 58</span></div>'
              f'<div class="tek" style="margin-top:1mm;font-size:8.4pt;font-weight:600;color:{OKYANUS}">www.miaparkocean.com</div></div>'
            + harita
            + f'<div class="a" style="left:{X(3, 12)}mm;top:160mm;width:{PANEL - 24}mm;display:grid;grid-template-columns:repeat(4,1fr);row-gap:5.4mm">{kutu}</div>'
            + f'<div class="a" style="left:{X(3, 12)}mm;top:221mm;width:{PANEL - 24}mm;text-align:center;font-size:5.8pt;font-weight:500;line-height:1.5;color:#52717e">'
              f'Broşürdeki görseller temsilidir; nihai projede farklılıklar olabilir.</div>')


# ---------------------------------------------------------------- İÇ YÜZ ----
def m2_cip(net, brut):
    cip = lambda et, v, koyu: (f'<div style="padding:1.4mm 2.6mm 1.2mm;border-radius:1.6mm;{"background:" + PETROL + ";color:#fff" if koyu else "border:.3mm solid " + AQUA + ";color:" + PETROL}">'
                               f'<span style="font-size:6pt;font-weight:700;letter-spacing:.14em;opacity:.85">{et}</span> '
                               f'<span style="font-size:10pt;font-weight:700">{v} m²</span></div>')
    return f'<div style="display:flex;gap:1.8mm">{cip("NET", net, True)}{cip("BRÜT", brut, False)}</div>'


def tip_basligi(panel, y, tip, ad, net, brut, w=None):
    w = w or PANEL - 24
    return (f'<div class="a" style="left:{X(panel, 12)}mm;top:{y}mm;width:{w}mm;display:flex;align-items:flex-end;justify-content:space-between;'
            f'padding-bottom:2.4mm;border-bottom:.3mm solid {AQUA}">'
            f'<div style="display:flex;align-items:baseline;gap:2.6mm"><span class="fr tek" style="font-size:26pt;line-height:.9;color:{PETROL}">{tip}</span>'
            f'<span class="tek" style="font-size:10pt;font-weight:700;letter-spacing:.2em;color:{PETROL}">{ad}</span></div>'
            + m2_cip(net, brut) + '</div>')


def liste(x, y, maddeler, ara=6.4, boyut=8.6):
    return "".join(f'<div class="a tek" style="left:{x}mm;top:{y + i * ara}mm;display:flex;align-items:center;gap:2.2mm;font-size:{boyut}pt;font-weight:600;color:#29505f">'
                   f'{ikon(ik, 4.6, OKYANUS, 1.6)}{t}</div>' for i, (ik, t) in enumerate(maddeler))


def plan(x, y, w, h, ad):
    return f'<img class="a" src="{src(os.path.join(K80, ad))}" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm;object-fit:contain">'


def ic_sol():
    fw = (PANEL - 24 - 3) / 2
    return (tip_basligi(0, 11, "1+0", "DAİRE", "23", "28")
            + plan(X(0, 9), 29, 84, 54, "plan-1-0-m.png")
            + liste(X(0, 96), 38, [("koltuk", "Yaşam alanı"), ("mutfak", "Amerikan mutfak"), ("banyo", "Banyo"), ("balkon", "Balkon")])
            + foto(X(0, 12), 86, fw, 33, "1-0-salon.jpg", "50% 60%") + foto(X(0, 12 + fw + 3), 86, fw, 33, "1-0-balkon.jpg", "50% 55%")
            + tip_basligi(0, 128, "1+1", "DAİRE", "36", "50")
            + plan(X(0, 9), 146, 84, 54, "plan-1-1-m.png")
            + liste(X(0, 96), 152, [("koltuk", "Salon"), ("yatak", "Yatak odası"), ("mutfak", "Amerikan mutfak"), ("banyo", "Banyo"), ("balkon", "Balkon")])
            + foto(X(0, 12), 203, fw, 33, "1-1-salon.jpg", "50% 60%") + foto(X(0, 12 + fw + 3), 203, fw, 33, "1-1-yatak.jpg", "50% 60%"))


def ic_sag():
    return (foto(X(3, 12), 11, PANEL - 24, 80, "2-1-kesit.jpg", "50% 50%")
            + tip_basligi(3, 98, "2+1", "BAHÇE DUBLEKS", "75", "100")
            + liste(X(3, 13), 117, [("koltuk", "Salon"), ("yatak", "Yatak odası"), ("yatak", "Çocuk odası"), ("mutfak", "Amerikan mutfak")])
            + liste(X(3, 72), 117, [("banyo", "Banyo"), ("filiz", "Geniş bahçe"), ("merdiven", "Dubleks konforu")])
            + foto(X(3, 12), 148, PANEL - 24, 64, "2-1-bahce.jpg", "50% 55%")
            + f'<div class="a" style="left:{X(3, 12)}mm;top:217mm;width:{PANEL - 24}mm;text-align:center;font-size:9.6pt;font-weight:600;letter-spacing:.26em;color:{PETROL}">'
              f'BAHÇELİ YAŞAMIN AYRICALIĞI</div>')


def ic_orta():
    sol, sag = KIRIM[0], KIRIM[2]
    w = sag - sol
    orta = sol + w / 2
    lw = 64
    ust = [("cetvel", "Modern<br>Tasarım"), ("balkon", "Geniş<br>Balkonlar"), ("gunes", "Mimari<br>Aydınlatma"),
           ("agac", "Detaylı<br>Peyzaj"), ("dalga", "Süs<br>Havuzları"), ("damla", "Kapalı<br>Havuz")]
    ust_s = "".join(f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;text-align:center">'
                    f'<div style="width:11mm;height:11mm;border-radius:50%;border:.3mm solid rgba(146,209,223,.8);background:rgba(4,40,58,.35);display:flex;align-items:center;justify-content:center">'
                    f'{ikon(ik, 6, "#fff", 1.4)}</div>'
                    f'<div style="margin-top:1.6mm;font-size:7.6pt;font-weight:600;line-height:1.25;color:#fff">{t}</div></div>' for ik, t in ust)
    alt = [("asansor", "Asansör", "Her blokta 2 adet"), ("kalkan", "Deprem", "Güvenliği"), ("otopark", "Kapalı", "Otopark"),
           ("kilit", "7/24", "Güvenlik"), ("spor", "Sosyal", "Yaşam Alanları")]
    alt_s = ""
    for i, (ik, a, bb) in enumerate(alt):
        alt_s += (f'<div style="flex:1;display:flex;align-items:center;justify-content:center;gap:2.6mm;color:#fff">{ikon(ik, 8.4, "#fff", 1.3)}'
                  f'<div style="line-height:1.2"><div class="tek" style="font-size:9.6pt;font-weight:700">{a}</div>'
                  f'<div class="tek" style="font-size:{7 if i == 0 else 8.6}pt;font-weight:{500 if i == 0 else 600};opacity:{.85 if i == 0 else 1}">{bb}</div></div></div>')
        if i < len(alt) - 1:
            alt_s += '<span style="width:.25mm;height:9mm;background:rgba(146,209,223,.45)"></span>'
    return (f'<div class="a" style="left:{sol}mm;top:0;width:{w}mm;height:{YUK}mm;overflow:hidden;background:{DERIN}">'
            f'<img src="{kay("ana-gorsel.jpg")}" style="position:absolute;left:0;top:0;width:100%;height:{YUK - 30}mm;object-fit:cover;object-position:50% 58%">'
            f'<div style="position:absolute;left:0;right:0;top:0;height:{YUK - 30}mm;background:linear-gradient(180deg,rgba(4,40,58,.95) 0,rgba(4,40,58,.82) 17%,rgba(4,40,58,.35) 31%,'
            f'rgba(4,40,58,0) 40%,rgba(4,40,58,0) 88%,rgba(4,40,58,.85) 100%)"></div>'
            f'<div style="position:absolute;left:0;right:0;bottom:0;height:31mm;background:{DERIN_G}"></div></div>'
            f'<img class="a" src="{LOGO_BEYAZ}" style="left:{orta - lw / 2}mm;top:8mm;width:{lw}mm">'
            f'<div class="a" style="left:{sol + 22}mm;top:{14 + lw * 3288 / 4764}mm;width:{w - 44}mm;display:flex">{ust_s}</div>'
            f'<div class="a" style="left:{sol + 8}mm;top:{YUK - 28}mm;width:{w - 16}mm;display:flex;align-items:center">{alt_s}</div>'
            f'<div class="a" style="left:{sol}mm;top:{YUK - 13.2}mm;width:{w}mm;display:flex;align-items:center;justify-content:center;gap:5mm">'
            f'<span style="width:22mm;height:.3mm;background:rgba(146,209,223,.55)"></span>'
            f'<span style="display:flex;align-items:center;gap:2mm">{ikon("tel", 4.6, AQUA, 2)}<span class="tek" style="font-size:13pt;font-weight:700;letter-spacing:.04em;color:#fff">444 10 58</span></span>'
            f'<span class="tek" style="font-size:8.4pt;font-weight:600;color:{AQUA}">miaparkocean.com</span>'
            f'<span style="width:22mm;height:.3mm;background:rgba(146,209,223,.55)"></span></div>')


# ---------------------------------------------------------------- BELGE ----
def belge(kilavuz=False):
    k1 = k2 = ""
    if kilavuz:
        cizgi = "".join(f'<div class="kilavuz" style="left:{x}mm"></div>' for x in KIRIM) + '<div class="kilavuz-kirp"></div>'
        et = lambda adlar: "".join(f'<div class="etiket" style="left:{TASMA + i * PANEL + 2}mm">{a}</div>' for i, a in enumerate(adlar))
        k1 = cizgi + et(["Proje Detayları", "Yaşam Alanları", "ÖN KAPAK", "Lokasyon"])
        k2 = cizgi + et(["1+0 · 1+1", "Proje görseli", "Proje görseli", "2+1 Bahçe Dubleks"])
    dis = acik_zemin(0, 2) + acik_zemin(3, 4) + dis_detaylar() + dis_yasam() + dis_lokasyon() + dalga(0) + dalga(1, True) + dalga(3) + dis_kapak()
    ic = acik_zemin(0, 1) + acik_zemin(3, 4) + ic_sol() + ic_sag() + dalga(0) + dalga(3, True) + ic_orta()
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="sayfa" id="dis">{dis}{k1}</div><div class="sayfa" id="ic">{ic}{k2}</div></body></html>')


RENDER_JS = b.RENDER_JS.replace("width: 3100, height: 1200", "width: 2400, height: 1100")


def kirp(yol, oran, cikti, konum=(.5, .5), marka=True, keskin=True):
    """Görseli hedef orana kırpar, marka renklerine çeker, baskı için hafif keskinleştirir."""
    im = Image.open(yol).convert("RGB")
    w, h = im.size
    if w / h > oran:
        nw = round(h * oran)
        x0 = round((w - nw) * konum[0])
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = round(w / oran)
        y0 = round((h - nh) * konum[1])
        im = im.crop((0, y0, w, y0 + nh))
    if marka:
        im = b.markaya_cek(im)
    if keskin:
        im = im.filter(ImageFilter.UnsharpMask(1.0, 40, 2))
    im.save(os.path.join(KAYNAK, cikti), quality=94, subsampling=0)
    return im.size


def hazirla():
    os.makedirs(KAYNAK, exist_ok=True)
    fk = lambda ad: os.path.join(ROOT, "film-source", "higgsfield-kare", ad)
    ic = lambda ad: os.path.join(ROOT, "public", "images", "ic-mekan", ad)
    im = lambda ad: os.path.join(ROOT, "public", "images", ad)
    buyuk = lambda ad, yedek: os.path.join(KAYNAK, ad) if os.path.exists(os.path.join(KAYNAK, ad)) else yedek
    # (kaynak, hedef oran = genişlik/yükseklik mm, çıktı, kırpma konumu, baskıdaki genişlik mm)
    isler = [
        (fk("21-balkon-disaridan.jpg"), 62 / 36.5, "detay-balkon.jpg", (.5, .45), 62),
        (fk("03-cephe.jpg"), 62 / 36.5, "detay-cephe.jpg", (.5, .3), 62),
        (im("night-gate.webp"), 62 / 36.5, "detay-aydinlatma.jpg", (.5, .5), 62),
        (ic("09-loft-salon.webp"), 62 / 36.5, "detay-ic-mekan.jpg", (.5, .5), 62),
        (os.path.join(KAYNAK, "kapali-havuz.png"), 62 / 36.5, "detay-havuz.jpg", (.5, .5), 62),
        (fk("04-avlu.jpg"), (PANEL - 24) / 112, "yasam-avlu.jpg", (.5, .62), PANEL - 24),
        (fk("25-sus-havuzu.jpg"), (PANEL - 24) / 52, "yasam-havuz.jpg", (.5, .62), PANEL - 24),
        (buyuk("kapak-4k.png", fk("06-aksam.jpg")), (KIRIM[2] - KIRIM[1]) / YUK, "kapak.jpg", (.5, .5), KIRIM[2] - KIRIM[1]),
        (ic("01-1plus0-salon.webp"), 62.75 / 33, "1-0-salon.jpg", (.5, .6), 62.75),
        (ic("03-1plus0-balkon.webp"), 62.75 / 33, "1-0-balkon.jpg", (.5, .55), 62.75),
        (ic("05-1plus1-salon.webp"), 62.75 / 33, "1-1-salon.jpg", (.5, .6), 62.75),
        (ic("06-1plus1-yatak-odasi.webp"), 62.75 / 33, "1-1-yatak.jpg", (.5, .6), 62.75),
        (im("unit-2plus1-cutaway.webp"), (PANEL - 24) / 80, "2-1-kesit.jpg", (.5, .5), PANEL - 24),
        (ic("14-dubleks-bahcesi.webp"), (PANEL - 24) / 64, "2-1-bahce.jpg", (.5, .55), PANEL - 24),
        (buyuk("ana-gorsel-4k.png", os.path.join(K80, "ana-gorsel.png")), (KIRIM[2] - KIRIM[0]) / (YUK - 30), "ana-gorsel.jpg", (.5, .58), KIRIM[2] - KIRIM[0]),
    ]
    rapor = []
    for yol, oran, cikti, konum, mm in isler:
        w, h = kirp(yol, oran, cikti, konum)
        rapor.append((cikti, os.path.relpath(yol, ROOT), round(w / (mm / 25.4))))
    harita_uret(os.path.join(KAYNAK, "harita.jpg"))
    rapor.append(("harita.jpg", "Sentinel-2 karoları", 600))
    return rapor


def main():
    os.makedirs(OUT, exist_ok=True)
    rapor = hazirla()
    print("  Görsel çözünürlükleri (baskıdaki etkin dpi):")
    for c, k, d in rapor:
        print(f"    {c:22s} {d:4d} dpi  ← {k}")
    g = tempfile.mkdtemp(prefix="brosur61-")
    html, kil = os.path.join(g, "brosur.html"), os.path.join(g, "kilavuz.html")
    open(html, "w", encoding="utf-8").write(belge())
    open(kil, "w", encoding="utf-8").write(belge(kilavuz=True))
    pdf = os.path.join(OUT, "mia-brosur-61x26-baski.pdf")
    png = {k: os.path.join(g, k + ".png") for k in ("ic", "dis", "ic-kilavuz", "dis-kilavuz")}
    js, jp = os.path.join(g, "render.cjs"), os.path.join(g, "is.json")
    open(js, "w").write(RENDER_JS)
    json.dump(dict(html=html, kilavuzHtml=kil, pdf=pdf, png=png), open(jp, "w"))
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, jp], check=True, env={**os.environ, "NODE_PATH": npm})
    print("  →", os.path.relpath(pdf, ROOT), f"{os.path.getsize(pdf) / 1048576:.1f} MB")
    for k, ad in (("dis", "onizleme-dis-yuz.jpg"), ("ic", "onizleme-ic-yuz.jpg"), ("dis-kilavuz", "onizleme-dis-yuz-kirimli.jpg"), ("ic-kilavuz", "onizleme-ic-yuz-kirimli.jpg")):
        im = Image.open(png[k]).convert("RGB")
        im.save(os.path.join(OUT, ad), quality=90)
        print("  →", os.path.relpath(os.path.join(OUT, ad), ROOT), im.size)


if __name__ == "__main__":
    main()
