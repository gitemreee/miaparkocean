#!/usr/bin/env python3
"""
4 panelli broşür, 61×26 cm (her panel 152,5×260 mm), çift yüz: müşterinin Canva tasarımının
(Ocean_Dis_Yuz_Yeni_Baski, 610×260 mm) marka kimliğine çekilmiş, yüksek çözünürlüklü yeniden kurulumu.

Panel sırası ve içerik Canva'daki gibi:
  DIŞ YÜZ (sayfa 1): Daire Planları | Yaşam Alanları | ÖN KAPAK (gündüz, kampanya) | Lokasyon (doğal renkli uydu)
  İÇ YÜZ  (sayfa 2): dört panel boyunca tek karşıdan fotoğraf (kapıda tabela); üzerinde çizgiyle bağlanan
                     yuvarlak fotoğraflı açıklamalar: 1+0, 1+1, 2+1, kapalı havuz, avlu, süs havuzları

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
def m2_cip(net, brut):
    cip = lambda et, v, koyu: (f'<div style="padding:1.4mm 2.6mm 1.2mm;border-radius:1.6mm;{"background:" + PETROL + ";color:#fff" if koyu else "border:.3mm solid " + AQUA + ";color:" + PETROL}">'
                               f'<span style="font-size:6pt;font-weight:700;letter-spacing:.14em;opacity:.85">{et}</span> '
                               f'<span style="font-size:10pt;font-weight:700">{v} m²</span></div>')
    return f'<div style="display:flex;gap:1.8mm">{cip("NET", net, True)}{cip("BRÜT", brut, False)}</div>'


def tip_basligi(panel, y, tip, ad, net, brut):
    return (f'<div class="a" style="left:{X(panel, 12)}mm;top:{y}mm;width:{PANEL - 24}mm;display:flex;align-items:flex-end;justify-content:space-between;'
            f'padding-bottom:2.2mm;border-bottom:.3mm solid {AQUA}">'
            f'<div style="display:flex;align-items:baseline;gap:2.4mm"><span class="fr tek" style="font-size:24pt;line-height:.9;color:{PETROL}">{tip}</span>'
            f'<span class="tek" style="font-size:9pt;font-weight:700;letter-spacing:.18em;color:{PETROL}">{ad}</span></div>'
            + m2_cip(net, brut) + '</div>')


def liste(x, y, maddeler, ara=6.2, boyut=8.2):
    return "".join(f'<div class="a tek" style="left:{x}mm;top:{y + i * ara}mm;display:flex;align-items:center;gap:2.2mm;font-size:{boyut}pt;font-weight:600;color:#29505f">'
                   f'{ikon(ik, 4.4, OKYANUS, 1.6)}{t}</div>' for i, (ik, t) in enumerate(maddeler))


def plan(x, y, w, h, ad):
    return f'<img class="a" src="{src(os.path.join(K80, ad))}" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm;object-fit:contain">'


def dis_planlar():
    kat = lambda x, y, ad: f'<div class="a tek" style="left:{x}mm;top:{y}mm;width:42mm;text-align:center;font-size:6.4pt;font-weight:700;letter-spacing:.2em;color:{OKYANUS}">{ad}</div>'
    return (baslik(0, "MİA Park Ocean", "Daire Planları")
            + tip_basligi(0, 32, "1+0", "DAİRE", "23", "28")
            + plan(X(0, 10), 47, 76, 49, "plan-1-0-m.png")
            + liste(X(0, 94), 56, [("koltuk", "Yaşam alanı"), ("mutfak", "Amerikan mutfak"), ("banyo", "Banyo"), ("balkon", "Balkon")])
            + tip_basligi(0, 100, "1+1", "DAİRE", "36", "50")
            + plan(X(0, 10), 115, 76, 49, "plan-1-1-m.png")
            + liste(X(0, 94), 121, [("koltuk", "Salon"), ("yatak", "Yatak odası"), ("mutfak", "Amerikan mutfak"), ("banyo", "Banyo"), ("balkon", "Balkon")])
            + tip_basligi(0, 168, "2+1", "BAHÇE DUBLEKS", "75", "100")
            + plan(X(0, 9), 182, 42, 42, "plan-2-1-alt-m.png") + plan(X(0, 52), 182, 42, 42, "plan-2-1-ust-m.png")
            + kat(X(0, 9), 225, "ALT KAT") + kat(X(0, 52), 225, "ÜST KAT")
            + liste(X(0, 98), 185, [("koltuk", "Salon"), ("yatak", "Yatak odası"), ("yatak", "Çocuk odası"), ("mutfak", "Amerikan mutfak"), ("banyo", "Banyo"), ("filiz", "Geniş bahçe")], 5.9, 7.8))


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
    lw = 80
    lh = lw * b.LOGO_ORAN
    yok = "".join(f'<span class="tek" style="display:flex;align-items:center;gap:1.4mm">{eski.tik(3.8, AQUA, DERIN)}{t}</span>' for t in ("Banka yok", "Faiz yok", "Kefil yok", "Ara ödeme yok"))
    return (f'<div class="a" style="left:{x}mm;top:0;width:{w}mm;height:{YUK}mm;overflow:hidden;background:{DERIN}">'
            f'<img src="{kay("kapak.jpg")}" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;object-position:50% 50%">'
            f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,{KREM} 0,rgba(242,249,251,.97) 29%,rgba(242,249,251,.55) 34.5%,rgba(242,249,251,0) 40%,'
            f'rgba(4,40,58,0) 64%,rgba(6,60,84,.82) 71%,rgba(5,52,74,.97) 77%,{DERIN} 100%)"></div></div>'
            f'<img class="a" src="{LOGO}" style="left:{x + (w - lw) / 2}mm;top:14mm;width:{lw}mm">'
            f'<div class="a tek" style="left:{x}mm;top:{20 + lh}mm;width:{w}mm;text-align:center;font-size:9pt;font-weight:700;letter-spacing:.3em;padding-left:.3em;color:{PETROL}">'
            f'İZMİT\'İN YENİ YAŞAM MERKEZİ</div>'
            f'<div class="a" style="left:{x}mm;top:197mm;width:{w}mm;text-align:center;color:#fff">'
            f'<div class="ust tek" style="font-size:6.8pt;color:{AQUA};padding-left:.3em">4 Blok · Zemin + 7 Kat · 1+0 · 1+1 · 2+1</div>'
            f'<div class="tek" style="margin-top:3mm;font-size:24pt;font-weight:700;letter-spacing:.02em;line-height:1">60 AY SABİT TAKSİT</div>'
            f'<div class="tek" style="margin-top:2.6mm;font-size:11pt;font-weight:600">699.000 TL\'den başlayan peşinat</div>'
            f'<div style="margin-top:3.6mm;display:flex;justify-content:center;gap:3.4mm;font-size:7.4pt;font-weight:600">{yok}</div>'
            f'<div style="margin:4mm auto 0;width:26mm;height:.4mm;background:{METAL}"></div>'
            f'<div style="margin-top:3.6mm;display:flex;align-items:center;justify-content:center;gap:2.4mm">{ikon("tel", 5.6, "#fff", 2)}'
            f'<span class="tek" style="font-size:18pt;font-weight:700;letter-spacing:.03em">444 10 58</span></div></div>'
            f'<div class="a" style="left:{x}mm;top:249.5mm;width:{w}mm;display:flex;justify-content:center;align-items:center;gap:2.6mm">'
            f'<span class="tek" style="font-size:5.4pt;font-weight:700;letter-spacing:.2em;color:{AQUA}">MÜTEAHHİT</span>'
            f'<img src="{TILDA_BEYAZ}" style="height:7mm"></div>')


YAKIN = [("yol", "D-100 Karayolu", "1 dk"), ("dalga", "İzmit Sahili", "2 dk"), ("canta", "41 Burda · Outlet", "2 dk"), ("bina", "Şehir Merkezi", "5 dk"),
         ("hastane", "Şehir Hastanesi", "5 dk"), ("araba", "TEM Otoyolu", "5 dk"), ("canta", "Symbol AVM", "7 dk"), ("okul", "Kocaeli Üniversitesi", "10 dk")]
HARITA = dict(x=X(3, 12), y=36, w=PANEL - 24, h=112, z=14, m_mm=107.0, merkez=(40.7750, 29.9450))
NOKTA = [  # haritadaki yerler: ad, enlem, boylam, etiketin tarafı
    ("Şehir Merkezi", 40.77211, 29.95056, "sag"), ("Şehir Hastanesi", 40.78309, 29.96064, "sag"), ("Kocaeli Üniversitesi", 40.81874, 29.92291, "sag"),
    ("Symbol AVM", 40.75787, 29.97956, "sag"), ("41 Burda AVM · İzmit Outlet", 40.75675, 29.94756, "sol"),
]


def _harita_k():
    mpp = 156543.03392 * math.cos(math.radians(HARITA["merkez"][0])) / 2 ** HARITA["z"]
    return HARITA["m_mm"] / mpp                              # mm başına karo pikseli


def harita_uret(yol):
    """Lokasyon paneli haritası: doğal renkli uydu görüntüsü (Sentinel-2), hafif canlandırılmış."""
    from PIL import ImageEnhance
    z, k = HARITA["z"], _harita_k()
    w, h = round(HARITA["w"] * k), round(HARITA["h"] * k)
    cx, cy = rd.mpx(*HARITA["merkez"], z)
    x0, y0 = cx - w / 2, cy - h / 2
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int((x0 + w) // 256), int((y0 + h) // 256)
    os.makedirs(rd.ONBELLEK, exist_ok=True)
    isler = [(rd.UYDU.format(z=z, x=x, y=y), os.path.join(rd.ONBELLEK, f"{z}-{x}-{y}.jpg")) for x in range(tx0, tx1 + 1) for y in range(ty0, ty1 + 1)]
    with ThreadPoolExecutor(12) as havuz:
        list(havuz.map(lambda a: rd._indir(*a), isler))
    im = Image.new("RGB", (w, h))
    for x in range(tx0, tx1 + 1):
        for y in range(ty0, ty1 + 1):
            im.paste(Image.open(os.path.join(rd.ONBELLEK, f"{z}-{x}-{y}.jpg")).convert("RGB"), (round(x * 256 - x0), round(y * 256 - y0)))
    im = im.resize((w * 2, h * 2), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(1.16)
    im = ImageEnhance.Contrast(im).enhance(1.14)
    im = ImageEnhance.Color(im).enhance(1.22)
    im.filter(ImageFilter.UnsharpMask(1.4, 70, 2)).save(yol, quality=93)
    return round(w * 2 / (HARITA["w"] / 25.4))


def harita_konum(lat, lon):
    """Enlem/boylam → harita kutusu içi mm."""
    z, k = HARITA["z"], _harita_k()
    px, py = rd.mpx(lat, lon, z)
    cx, cy = rd.mpx(*HARITA["merkez"], z)
    return HARITA["w"] / 2 + (px - cx) / k, HARITA["h"] / 2 + (py - cy) / k


def dis_lokasyon():
    hx, hy, hw, hh = HARITA["x"], HARITA["y"], HARITA["w"], HARITA["h"]
    px, py = harita_konum(rd.LAT, rd.LON)
    et = ""
    for ad, la, lo, taraf in NOKTA:
        x, y = harita_konum(la, lo)
        yer = f"right:{hw - x + 2.6:.1f}mm" if taraf == "sol" else f"left:{x + 2.6:.1f}mm"
        et += (f'<div class="a" style="left:{x - 1.3:.1f}mm;top:{y - 1.3:.1f}mm;width:2.6mm;height:2.6mm;border-radius:50%;background:#fff;border:.6mm solid {PETROL};'
               f'box-shadow:0 .3mm 1mm rgba(0,0,0,.5)"></div>'
               f'<div class="a tek" style="top:{y - 2.5:.1f}mm;{yer};padding:1mm 2mm .9mm;border-radius:1.4mm;background:rgba(255,255,255,.95);color:{PETROL};'
               f'font-size:6.8pt;font-weight:700;box-shadow:0 .5mm 1.6mm rgba(0,0,0,.4)">{ad}</div>')
    lg = 30
    rw, rh = lg + 6, lg * b.LOGO_ORAN + 4.8
    rozet = (f'<div class="a" style="left:{px - 2.6:.1f}mm;top:{py - 2.6:.1f}mm;width:5.2mm;height:5.2mm;border-radius:50%;background:{PETROL};border:1mm solid #fff;'
             f'box-shadow:0 0 0 .7mm rgba(4,40,58,.55),0 .6mm 2mm rgba(0,0,0,.5)"></div>'
             f'<div class="a" style="left:{px - rw - 7:.1f}mm;top:{py - rh / 2:.1f}mm">'
             f'<div style="position:absolute;right:-1.9mm;top:{rh / 2 - 2.1:.1f}mm;width:4.2mm;height:4.2mm;background:#fff;transform:rotate(45deg);box-shadow:0 1mm 3mm rgba(0,0,0,.3)"></div>'
             f'<div style="position:relative;padding:2.6mm 3mm 2.2mm;border-radius:2.6mm;background:#fff;box-shadow:0 1.4mm 4mm rgba(0,0,0,.45)">'
             f'<img src="{LOGO}" style="display:block;width:{lg}mm"></div></div>')
    harita = (f'<div class="a" style="left:{hx}mm;top:{hy}mm;width:{hw}mm;height:{hh}mm;border-radius:3mm;overflow:hidden;box-shadow:0 1.2mm 3.6mm rgba(4,40,58,.3)">'
              f'<img src="{kay("harita.jpg")}" style="width:100%;height:100%;display:block">'
              f'<div style="position:absolute;left:0;top:0;width:{hw}mm;height:{hh}mm">{et}{rozet}</div>'
              f'<div class="tek" style="position:absolute;right:2mm;bottom:1.4mm;font-size:4.8pt;font-weight:600;color:#fff;text-shadow:0 0 1mm rgba(0,0,0,.9)">Uydu: Copernicus Sentinel-2 · EOX, CC BY 4.0</div></div>')
    kutu = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;text-align:center">'
                   f'<div style="width:11.5mm;height:11.5mm;border-radius:50%;background:#fff;border:.3mm solid {AQUA};display:flex;align-items:center;justify-content:center;'
                   f'box-shadow:0 .6mm 1.8mm rgba(4,40,58,.14)">{ikon(ik, 6, PETROL, 1.5)}</div>'
                   f'<div class="tek" style="margin-top:1.8mm;font-size:7pt;font-weight:600;color:#29505f">{ad}</div>'
                   f'<div class="tek" style="margin-top:.4mm;font-size:10.5pt;font-weight:700;color:{PETROL}">{sure}</div></div>' for ik, ad, sure in YAKIN)
    return (baslik(3, "Konum", "Lokasyon")
            + f'<div class="a" style="right:{GEN - X(4) + 12}mm;top:13mm;text-align:right">'
              f'<div style="display:flex;align-items:center;justify-content:flex-end;gap:1.8mm">{ikon("tel", 4.6, PETROL, 2)}'
              f'<span class="tek" style="font-size:15pt;font-weight:700;color:{PETROL}">444 10 58</span></div>'
              f'<div class="tek" style="margin-top:1mm;font-size:8.4pt;font-weight:600;color:{OKYANUS}">www.miaparkocean.com</div></div>'
            + harita
            + f'<div class="a" style="left:{X(3, 10)}mm;top:158mm;width:{PANEL - 20}mm;display:grid;grid-template-columns:repeat(4,1fr);row-gap:5.4mm">{kutu}</div>'
            + f'<div class="a" style="left:{X(3, 12)}mm;top:219mm;width:{PANEL - 24}mm;text-align:center;font-size:6pt;font-weight:500;line-height:1.5;color:#52717e">'
              f'Süreler yaklaşık araç mesafesidir. Broşürdeki görseller temsilidir; nihai projede farklılıklar olabilir.</div>')


# ---------------------------------------------------------------- İÇ YÜZ ----
# Dört panel boyunca tek fotoğraf; üzerinde çizgiyle bağlanan yuvarlak fotoğraflı açıklamalar (filmdeki işaretler gibi).
# kart = (sol, üst) sayfa mm; hedef = çizginin indiği nokta. Konumlar geneldir (belirli bir daireyi göstermez).
KART_W, KART_H = 121, 44
YAN = [
    dict(ad="1+0 Daire", m2=("23", "28"), yazi="Yaşam alanı · Amerikan mutfak<br>Banyo · Balkon", foto="c-1-0.jpg", kart=(9, 38), yon="sol", hedef=(190, 131)),
    dict(ad="2+1 Bahçe Dubleks", m2=("75", "100"), yazi="Salon · Yatak odası · Çocuk odası<br>Amerikan mutfak · Geniş bahçe", foto="c-2-1.jpg", kart=(9, 150), yon="sol", hedef=(181, 195)),
    dict(ad="1+1 Daire", m2=("36", "50"), yazi="Salon · Yatak odası<br>Amerikan mutfak · Banyo · Balkon", foto="c-1-1.jpg", kart=(GEN - 9 - KART_W, 38), yon="sag", hedef=(426, 131)),
    dict(ad="Kapalı Havuz ve Wellness", m2=None, yazi="Yarı olimpik kapalı yüzme havuzu,<br>fitness salonu, sauna ve Türk hamamı", foto="c-havuz.jpg", kart=(GEN - 9 - KART_W, 150), yon="sag", hedef=(436, 195)),
]
GOK = [  # gökyüzündeki küçük yuvarlaklar: merkez x, hedef (x, y)
    dict(ad="Peyzajlı Avlu ve Yürüyüş Yolları", foto="c-yol.jpg", x=222, hedef=(295, 164)),
    dict(ad="Süs Havuzları", foto="c-sus.jpg", x=GEN - 222, hedef=(321, 177)),
]


def _nokta(x, y):
    return (f'<div class="a" style="left:{x - 2.4}mm;top:{y - 2.4}mm;width:4.8mm;height:4.8mm;border-radius:50%;background:rgba(255,255,255,.35);border:.3mm solid #fff"></div>'
            f'<div class="a" style="left:{x - 1.2}mm;top:{y - 1.2}mm;width:2.4mm;height:2.4mm;border-radius:50%;background:#fff;box-shadow:0 0 1.2mm rgba(4,40,58,.8)"></div>')


def _cizgi(noktalar):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in noktalar)
    return (f'<polyline points="{p}" fill="none" stroke="rgba(4,40,58,.45)" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polyline points="{p}" fill="none" stroke="#fff" stroke-width=".45" stroke-linecap="round" stroke-linejoin="round"/>')


def ic_yuz():
    orta = GEN / 2
    lw = 58
    lh = lw * 3288 / 4764
    cizgi, kart, nokta = "", "", ""
    for c in YAN:
        kx, ky = c["kart"]
        sol = c["yon"] == "sol"
        d = KART_H - 4                                           # yuvarlak fotoğrafın çapı
        fx = kx + 2 if sol else kx + KART_W - 2 - d
        tx = kx + KART_H + 3 if sol else kx + 9
        tw = KART_W - KART_H - 12
        m2 = (f'<div style="margin-top:2mm">{m2_cip(*c["m2"])}</div>' if c["m2"] else "")
        kart += (f'<div class="a" style="left:{kx}mm;top:{ky}mm;width:{KART_W}mm;height:{KART_H}mm;border-radius:{KART_H / 2}mm;background:rgba(255,255,255,.95);'
                 f'box-shadow:0 1.6mm 5mm rgba(4,40,58,.35)"></div>'
                 f'<div class="a" style="left:{fx}mm;top:{ky + 2}mm;width:{d}mm;height:{d}mm;border-radius:50%;overflow:hidden;box-shadow:inset 0 0 0 .3mm {AQUA}">'
                 f'<img src="{kay(c["foto"])}" style="width:100%;height:100%;object-fit:cover;display:block"></div>'
                 f'<div class="a" style="left:{tx}mm;top:{ky}mm;width:{tw}mm;height:{KART_H}mm;display:flex;flex-direction:column;justify-content:center">'
                 f'<div class="fr tek" style="font-size:{15 if len(c["ad"]) < 18 else 12.4}pt;line-height:1.1;color:{PETROL}">{c["ad"]}</div>{m2}'
                 f'<div class="tek" style="margin-top:2mm;font-size:7.4pt;font-weight:600;line-height:1.5;color:#29505f">{c["yazi"]}</div></div>')
        bas = (kx + KART_W - 1, ky + KART_H / 2 + 8) if sol else (kx + 1, ky + KART_H / 2 + 8)
        cizgi += _cizgi([bas, c["hedef"]])
        nokta += _nokta(*c["hedef"])
    for c in GOK:
        d, cy = 34, 31
        x = c["x"]
        ew = 66 if len(c["ad"]) > 20 else 34
        kart += (f'<div class="a" style="left:{x - d / 2 - 1.2}mm;top:{cy - d / 2 - 1.2}mm;width:{d + 2.4}mm;height:{d + 2.4}mm;border-radius:50%;background:#fff;box-shadow:0 1.6mm 5mm rgba(4,40,58,.4)"></div>'
                 f'<div class="a" style="left:{x - d / 2}mm;top:{cy - d / 2}mm;width:{d}mm;height:{d}mm;border-radius:50%;overflow:hidden">'
                 f'<img src="{kay(c["foto"])}" style="width:100%;height:100%;object-fit:cover;display:block"></div>'
                 f'<div class="a tek" style="left:{x - ew / 2}mm;top:{cy + d / 2 + 3.4}mm;width:{ew}mm;text-align:center;padding:1.6mm 0 1.4mm;border-radius:99mm;background:rgba(255,255,255,.95);'
                 f'font-size:8.6pt;font-weight:700;color:{PETROL};box-shadow:0 1mm 3mm rgba(4,40,58,.3)">{c["ad"]}</div>')
        hx, hy = c["hedef"]
        y1, y2 = cy + d / 2 + 10.4, cy + d / 2 + 19
        cizgi += _cizgi([(x, y1), (x, y2), (hx, y2), (hx, hy)])
        nokta += _nokta(hx, hy)
    olanak = [("asansor", "Asansör", "Her blokta 2 adet"), ("kalkan", "Deprem", "Güvenliği"), ("otopark", "Kapalı", "Otopark"), ("kilit", "7/24", "Güvenlik"),
              ("agac", "Çocuk", "Oyun Parkı"), ("spor", "Fitness · Sauna", "Türk Hamamı")]
    bant = ""
    for i, (ik, a, bb) in enumerate(olanak):
        cx = TASMA + (i + .5) * PANEL / 2
        bant += (f'<div class="a" style="left:{cx - 36}mm;top:{YUK - 21.5}mm;width:72mm;display:flex;align-items:center;justify-content:center;gap:2.8mm;color:#fff">{ikon(ik, 8.4, "#fff", 1.3)}'
                 f'<div style="line-height:1.22"><div class="tek" style="font-size:9.6pt;font-weight:700">{a}</div>'
                 f'<div class="tek" style="font-size:{7 if i == 0 else 8.6}pt;font-weight:{500 if i == 0 else 600};opacity:{.85 if i == 0 else 1}">{bb}</div></div></div>')
    px = X(3)
    bant += (f'<div class="a" style="left:{px}mm;top:{YUK - 23.5}mm;width:{PANEL}mm;text-align:center;color:#fff">'
             f'<div style="display:flex;align-items:center;justify-content:center;gap:2.2mm">{ikon("tel", 5, AQUA, 2)}'
             f'<span class="tek" style="font-size:16pt;font-weight:700;letter-spacing:.03em">444 10 58</span>'
             f'<span style="width:.25mm;height:5mm;background:rgba(146,209,223,.6);margin:0 1.6mm"></span>'
             f'<span class="tek" style="font-size:8.6pt;font-weight:600;color:{AQUA}">miaparkocean.com</span></div>'
             f'<div class="tek" style="margin-top:1.8mm;font-size:5.6pt;font-weight:500;color:rgba(255,255,255,.8)">Görseller ve konum işaretleri temsilidir; nihai projede farklılıklar olabilir.</div></div>')
    return (f'<div class="a" style="left:0;top:0;width:{GEN}mm;height:{YUK}mm;overflow:hidden;background:{DERIN}">'
            f'<img src="{kay("panorama-baski.jpg")}" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;object-position:50% 50%">'
            f'<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,40,58,.5) 0,rgba(4,40,58,.22) 14%,rgba(4,40,58,0) 30%,rgba(4,40,58,0) 84%,'
            f'rgba(4,40,58,.8) 90%,rgba(4,40,58,.96) 95%,{DERIN} 100%)"></div></div>'
            f'<svg class="a" style="left:0;top:0;width:{GEN}mm;height:{YUK}mm" viewBox="0 0 {GEN} {YUK}">{cizgi}</svg>'
            + nokta + kart
            + f'<img class="a" src="{LOGO_BEYAZ}" style="left:{orta - lw / 2}mm;top:9mm;width:{lw}mm;filter:drop-shadow(0 .6mm 2mm rgba(4,40,58,.45))">'
            + bant)


# ---------------------------------------------------------------- BELGE ----
def belge(kilavuz=False):
    k1 = k2 = ""
    if kilavuz:
        cizgi = "".join(f'<div class="kilavuz" style="left:{x}mm"></div>' for x in KIRIM) + '<div class="kilavuz-kirp"></div>'
        et = lambda adlar: "".join(f'<div class="etiket" style="left:{TASMA + i * PANEL + 2}mm">{a}</div>' for i, a in enumerate(adlar))
        k1 = cizgi + et(["Daire Planları", "Yaşam Alanları", "ÖN KAPAK", "Lokasyon"])
        k2 = cizgi + et(["İÇ YÜZ · 1", "İÇ YÜZ · 2", "İÇ YÜZ · 3", "İÇ YÜZ · 4"])
    dis = acik_zemin(0, 2) + acik_zemin(3, 4) + dis_planlar() + dis_yasam() + dis_lokasyon() + dalga(0) + dalga(1, True) + dalga(3) + dis_kapak()
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="sayfa" id="dis">{dis}{k1}</div><div class="sayfa" id="ic">{ic_yuz()}{k2}</div></body></html>')


RENDER_JS = b.RENDER_JS.replace("width: 3100, height: 1200", "width: 2400, height: 1100")


def markaya_cek_serit(im, serit=384):
    """markaya_cek'i büyük görsellerde şerit şerit uygular (bellek için)."""
    cikti = Image.new("RGB", im.size)
    for y in range(0, im.height, serit):
        cikti.paste(b.markaya_cek(im.crop((0, y, im.width, min(im.height, y + serit)))), (0, y))
    return cikti


def kirp(yol, oran, cikti, konum=(.5, .5), marka=True, keskin=True, en_px=None):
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
    if en_px and im.width > en_px:
        im = im.resize((en_px, round(en_px / oran)), Image.LANCZOS)
    if marka:
        im = markaya_cek_serit(im)
    if keskin:
        im = im.filter(ImageFilter.UnsharpMask(1.0, 40, 2))
    im.save(os.path.join(KAYNAK, cikti), quality=94, subsampling=0)
    return im.size


PANO = dict(w=3840, h=1648, karo=2197, sag_x=1643)        # üretilen panorama ve 4K'ya büyütülen iki karo


def panorama_birlestir(sol_yol, sag_yol):
    """İki karo hâlinde 4K'ya büyütülen panoramayı tek görselde birleştirir (kaynak/panorama-7k.jpg).

    Her karonun alçak frekansı (renk, ton) özgün görsele eşitlenir; dikiş, binaları ve tabelayı kesmeyen bir yoldan geçer."""
    asil = Image.open(os.path.join(KAYNAK, "panorama.png")).convert("RGB")
    f = 4096 / PANO["karo"]
    H, W = 3072, round(PANO["w"] * f)

    def duzelt(yol, x0):
        t = Image.open(yol).convert("RGB")
        if t.size != (4096, H):
            t = t.resize((4096, H), Image.LANCZOS)
        o = asil.crop((x0, 0, x0 + PANO["karo"], PANO["h"])).resize((4096, H), Image.LANCZOS)
        a = (np.asarray(t, np.int16) + np.asarray(o.filter(ImageFilter.GaussianBlur(14)), np.int16)
             - np.asarray(t.filter(ImageFilter.GaussianBlur(14)), np.int16))
        return np.clip(a, 0, 255).astype(np.uint8)

    L, R = duzelt(sol_yol, 0), duzelt(sag_yol, PANO["sag_x"])
    sx = round(PANO["sag_x"] * f)                             # sağ karonun birleşik görseldeki başlangıcı
    cikti = np.zeros((H, W, 3), np.uint8)
    cikti[:, :sx] = L[:, :sx]
    cikti[:, 4096:] = R[:, 4096 - sx:W - sx]
    # Dikiş: üstte iki arka bloğun arasındaki boşluktan, altta giriş kapısının solundan geçer.
    y = np.arange(H) / H
    dikis = np.interp(y, [0, .585, .625, 1], [.4675, .4675, .434, .434]) * W
    x = np.arange(sx, 4096)[None, :]
    agirlik = np.clip((x - dikis[:, None]) / 24 + .5, 0, 1)[..., None]
    cikti[:, sx:4096] = (L[:, sx:] * (1 - agirlik) + R[:, :4096 - sx] * agirlik + .5).astype(np.uint8)
    Image.fromarray(cikti).save(os.path.join(KAYNAK, "panorama-7k.jpg"), quality=95, subsampling=0)


def hazirla():
    os.makedirs(KAYNAK, exist_ok=True)
    fk = lambda ad: os.path.join(ROOT, "film-source", "higgsfield-kare", ad)
    ic = lambda ad: os.path.join(ROOT, "public", "images", "ic-mekan", ad)
    kw = KIRIM[2] - KIRIM[1]
    # (kaynak, hedef oran = genişlik/yükseklik, çıktı, kırpma konumu, baskıdaki genişlik mm)
    isler = [
        (fk("04-avlu.jpg"), (PANEL - 24) / 112, "yasam-avlu.jpg", (.5, .62), PANEL - 24),
        (fk("25-sus-havuzu.jpg"), (PANEL - 24) / 52, "yasam-havuz.jpg", (.5, .62), PANEL - 24),
        (os.path.join(KAYNAK, "kapak-gunduz-4k.png"), kw / YUK, "kapak.jpg", (.5, .5), kw),
        (ic("01-1plus0-salon.webp"), 1, "c-1-0.jpg", (.62, .5), 40),
        (ic("05-1plus1-salon.webp"), 1, "c-1-1.jpg", (.6, .5), 40),
        (ic("14-dubleks-bahcesi.webp"), 1, "c-2-1.jpg", (.62, .5), 40),
        (os.path.join(KAYNAK, "kapali-havuz.jpg"), 1, "c-havuz.jpg", (.45, .5), 40),
        (fk("26-yuruyus-yolu.jpg"), 1, "c-yol.jpg", (.5, .68), 34),
        (fk("25-sus-havuzu.jpg"), 1, "c-sus.jpg", (.5, .66), 34),
        (os.path.join(KAYNAK, "panorama-7k.jpg"), GEN / YUK, "panorama-baski.jpg", (.5, .5), GEN),
    ]
    rapor = []
    for yol, oran, cikti, konum, mm in isler:
        w, h = kirp(yol, oran, cikti, konum, en_px=None if mm > 100 else 1200)
        rapor.append((cikti, os.path.relpath(yol, ROOT), round(w / (mm / 25.4))))
    rapor.append(("harita.jpg", "Sentinel-2 karoları (doğal renk)", harita_uret(os.path.join(KAYNAK, "harita.jpg"))))
    return rapor


def main():
    import sys
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) == 3:                                   # python3.13 build-brosur-61x26.py sol-4k.png sag-4k.png
        panorama_birlestir(sys.argv[1], sys.argv[2])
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
