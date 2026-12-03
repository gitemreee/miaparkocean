#!/usr/bin/env python3
"""
Arapça ve Farsça Meta reklam görselleri — 2 kreatif × 2 dil × 2 boyut (4:5 akış, 9:16 hikâye/Reels).

  1-fiyat : ödeme planı ve üç daire tipinin peşinat / aylık taksiti
  2-yasam : konum (dakika mesafeleri) ve site içi sosyal alanlar

Marka kimliği: asıl metalik logo, marka petrol mavisi paleti (broşürle aynı). Arapça metin IBM Plex Sans Arabic,
Farsça metin Vazirmatn (ikisi de Google Fonts, OFL; brand-source/fonts/arapca-farsca). Fiyatlar ve telefonlar
Latin rakamla (TL ile birlikte, iki kitle için de en okunaklı biçim); "1+1" gibi oda tipleri Türkiye'deki adıyla.
9:16 görsellerde önemli yazılar Meta'nın güvenli alanında (üstten 250 px, alttan ~670 px boş bırakılır).

Çıktı: sosyal-medya/meta-arapca-farsca/{ar,fa}-{1-fiyat,2-yasam}-{4x5,9x16}.jpg ve onizleme.jpg

    python3.13 scripts/build-reklam-arapca-farsca.py
"""

import importlib.util
import json
import os
import subprocess
import tempfile

from PIL import Image

KOK = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("br", os.path.join(KOK, "build-brosur-akordiyon-80x30.py"))
br = importlib.util.module_from_spec(spec)
spec.loader.exec_module(br)

ROOT = br.ROOT
OUT = os.path.join(ROOT, "sosyal-medya", "meta-arapca-farsca")
FONTLAR = os.path.join(ROOT, "brand-source", "fonts", "arapca-farsca")
DERIN, PETROL, OKYANUS, AQUA, BUZ, KREM = br.DERIN, br.PETROL, br.OKYANUS, br.AQUA, br.BUZ, br.KREM
YUZEY_G, DERIN_G = br.YUZEY_G, br.DERIN_G
LOGO = "file://" + os.path.join(ROOT, "baski", "brosur-akordiyon-80x30", "kaynak", "logo-mia.png")
WA = br.eski.WA.replace("mm;", "px;")

METIN = {
    "ar": dict(
        font="'IBM Plex Sans Arabic'", css="IBM-Plex-Sans-Arabic.css",
        f_ust="إزميت · تركيا",
        f_baslik="امتلك منزلك في تركيا<br>بأقساط ثابتة لمدة 60 شهراً",
        yoklar=["بدون بنك", "بدون فوائد", "بدون كفيل", "بدون دفعات إضافية"],
        tipler=[("استوديو", "1+0"), ("شقة", "1+1"), ("دوبلكس مع حديقة", "2+1")],
        pesin="الدفعة الأولى", aylik="القسط الشهري",
        wa="للتواصل عبر واتساب",
        y_ust="إزميت · منطقة MİA",
        y_baslik="حياة جديدة<br>على خليج إزميت",
        mesafe=[("دقيقتان", "إلى البحر"), ("دقيقتان", "إلى 41 Burda AVM و İzmit Outlet"), ("5 دقائق", "إلى وسط المدينة ومستشفى المدينة")],
        icinde="داخل المجمع",
        olanak=["مسبح داخلي نصف أولمبي", "صالة رياضية", "ساونا", "حمام تركي", "حديقة ألعاب للأطفال", "مواقف سيارات مغلقة", "أمن على مدار الساعة", "مساحات خضراء واسعة"],
        y_fiyat="دفعة أولى تبدأ من <b>699.000 TL</b> · أقساط ثابتة لمدة 60 شهراً",
    ),
    "fa": dict(
        font="'Vazirmatn'", css="Vazirmatn.css",
        f_ust="ازمیت · ترکیه",
        f_baslik="صاحب خانه در ترکیه شوید<br>با اقساط ثابت ۶۰ ماهه",
        yoklar=["بدون بانک", "بدون بهره", "بدون ضامن", "بدون پرداخت میانی"],
        tipler=[("استودیو", "1+0"), ("آپارتمان", "1+1"), ("دوبلکس با حیاط", "2+1")],
        pesin="پیش‌پرداخت", aylik="قسط ماهانه",
        wa="تماس از طریق واتس‌اپ",
        y_ust="ازمیت · منطقه MİA",
        y_baslik="زندگی تازه<br>در کنار خلیج ازمیت",
        mesafe=[("۲ دقیقه", "تا ساحل"), ("۲ دقیقه", "تا مرکز خرید 41 Burda و İzmit Outlet"), ("۵ دقیقه", "تا مرکز شهر و بیمارستان شهر")],
        icinde="در داخل مجموعه",
        olanak=["استخر سرپوشیده نیمه‌المپیک", "باشگاه بدنسازی", "سونا", "حمام ترکی", "زمین بازی کودکان", "پارکینگ سرپوشیده", "نگهبانی ۲۴ ساعته", "فضای سبز گسترده"],
        y_fiyat="پیش‌پرداخت از <b>699.000 TL</b> · اقساط ثابت ۶۰ ماهه",
    ),
}
FIYAT = [("699.000", "29.900"), ("999.000", "39.900"), ("2.000.000", "50.000")]
OLANAK_IKON = ["dalga", "spor", "alev", "damla", "gunes", "otopark", "kalkan", "agac"]
BOYUT = {"4x5": (1080, 1350), "9x16": (1080, 1920)}


def ikon(ad, s, renk, k=1.6):
    return (f'<svg viewBox="0 0 24 24" style="width:{s}px;height:{s}px;flex:none" fill="none" stroke="{renk}" stroke-width="{k}" '
            f'stroke-linecap="round" stroke-linejoin="round">{br.IKON[ad]}</svg>')


def tik(s, zemin, cizgi):
    return br.eski.tik(s, zemin, cizgi).replace("mm;", "px;")


def ltr(t):
    return f'<bdi dir="ltr" style="unicode-bidi:isolate">{t}</bdi>'


def iletisim(m, y, genis=True):
    return (f'<div class="a" style="left:60px;right:60px;top:{y}px;display:flex;align-items:center;justify-content:space-between;gap:20px;'
            f'padding:20px 30px;border-radius:24px;background:#fff;box-shadow:0 14px 34px rgba(4,40,58,.3)">'
            f'<div style="display:flex;align-items:center;gap:16px">{WA.format(s=54)}<div>'
            f'<div style="font-size:24px;font-weight:600;color:{OKYANUS}">{m["wa"]}</div>'
            f'<div style="font-size:42px;font-weight:700;color:{DERIN};line-height:1.1">{ltr("0540 028 00 41")}</div></div></div>'
            + (f'<div style="text-align:center;padding-inline-start:24px;border-inline-start:2px solid {BUZ}">{br.eski.ikon("tel", 36, PETROL, 2).replace("mm;", "px;")}'
               f'<div style="font-size:34px;font-weight:700;color:{PETROL};line-height:1.1">{ltr("444 10 58")}</div></div>' if genis else "")
            + '</div>')


def logo_ust(boy, y):
    return f'<img class="a" src="{LOGO}" style="left:{(1080 - boy) // 2}px;top:{y}px;width:{boy}px">'


# ---------------------------------------------------------------- kreatif 1: fiyat
def ust_blok(m, ust, baslik, ly, lg, boy):
    """Açık zeminde asıl logo, küçük üst satır ve başlık. Başlığın bittiği y'yi döndürür."""
    lh = round(lg * br.LOGO_ORAN)
    by = ly + lh + 14
    satir = baslik.count("<br>") + 1
    h = (logo_ust(lg, ly)
         + f'<div class="a" style="left:50px;right:50px;top:{by}px;text-align:center">'
           f'<div style="font-size:26px;font-weight:600;letter-spacing:.04em;color:{OKYANUS}">{ust}</div>'
           f'<div style="margin-top:6px;font-size:{boy}px;font-weight:700;line-height:1.26;color:{DERIN}">{baslik}</div></div>')
    return h, by + 44 + round(boy * 1.26 * satir)


def fiyat_satirlari(m, satir_h, buyuk=46):
    yok = "".join(f'<span style="display:inline-flex;align-items:center;gap:10px;padding:9px 18px;border-radius:99px;border:2px solid rgba(146,209,223,.55);'
                  f'font-size:25px;font-weight:600;color:#fff">{tik(25, AQUA, DERIN)}{t}</span>' for t in m["yoklar"])
    bas = (f'<div style="display:flex;padding-bottom:8px;font-size:21px;font-weight:600;color:{AQUA}"><div style="width:310px"></div>'
           f'<div style="flex:1">{m["pesin"]}</div><div style="width:250px">{m["aylik"]}</div></div>')
    satirlar = ""
    for i, ((ad, tip), (pesin, ay)) in enumerate(zip(m["tipler"], FIYAT)):
        satirlar += (f'<div style="display:flex;align-items:center;height:{satir_h}px;border-top:2px solid rgba(146,209,223,{.45 if i == 0 else .25})">'
                     f'<div style="width:310px;display:flex;align-items:baseline;gap:14px"><span style="font-size:42px;font-weight:700;color:#fff">{ltr(tip)}</span>'
                     f'<span style="font-size:23px;font-weight:600;color:{AQUA}">{ad}</span></div>'
                     f'<div style="flex:1;font-size:{buyuk}px;font-weight:700;color:#fff">{ltr(pesin + " <small style=font-size:24px>TL</small>")}</div>'
                     f'<div style="width:250px;font-size:{buyuk - 6}px;font-weight:700;color:#fff">{ltr(ay + " <small style=font-size:22px>TL</small>")}</div></div>')
    return f'<div style="display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-bottom:26px">{yok}</div>' + bas + satirlar


def fiyat(m, oran):
    w, h = BOYUT[oran]
    if oran == "4x5":
        ust, son = ust_blok(m, m["f_ust"], m["f_baslik"], 34, 250, 50)
        gy = son - 30                                                   # proje görseli şeridi
        py = gy + 270                                                   # fiyat paneli (görselin üstüne yuvarlak köşeyle biner)
        return (f'<div class="a" style="left:0;top:0;width:{w}px;height:{gy + 60}px;background:{KREM}"></div>'
                f'<img class="a" src="file://{KAYNAK_ANA}" style="left:0;top:{gy}px;width:{w}px;height:330px;object-fit:cover;object-position:50% 57%">'
                f'<div class="a" style="left:0;top:{gy}px;width:{w}px;height:90px;background:linear-gradient(180deg,{KREM},rgba(242,249,251,0))"></div>'
                + ust
                + f'<div class="a" style="left:0;top:{py}px;width:{w}px;height:{h - py}px;background:{YUZEY_G};border-radius:52px 52px 0 0"></div>'
                + f'<div class="a" style="left:56px;right:56px;top:{py + 32}px">{fiyat_satirlari(m, 112, 48)}</div>'
                + iletisim(m, h - 150))
    # 9:16 — önemli her şey 250–1250 px arasında; altı proje görseli
    ust, son = ust_blok(m, m["f_ust"], m["f_baslik"], 250, 230, 48)
    py = son + 18
    return (f'<img class="a" src="file://{KAYNAK_ANA}" style="left:0;top:0;width:{w}px;height:{h}px;object-fit:cover;object-position:50% 60%">'
            f'<div class="a" style="left:0;top:0;width:{w}px;height:{h}px;background:linear-gradient(180deg,{KREM} 0,{KREM} {son - 60}px,rgba(242,249,251,0) {son + 140}px,'
            f'rgba(4,40,58,0) 1330px,rgba(4,40,58,.7) 1920px)"></div>'
            + ust
            + f'<div class="a" style="left:36px;right:36px;top:{py}px;padding:28px 24px 22px;border-radius:40px;background:rgba(6,47,69,.93);box-shadow:0 20px 50px rgba(4,40,58,.45)">'
              f'{fiyat_satirlari(m, 84, 42)}</div>'
            + iletisim(m, 1292))


# ---------------------------------------------------------------- kreatif 2: yaşam
def mesafeler(m):
    return "".join(f'<div style="display:flex;align-items:center;gap:14px;padding:10px 22px 10px 12px;border-radius:99px;background:rgba(255,255,255,.95);'
                   f'box-shadow:0 10px 26px rgba(4,40,58,.25)">'
                   f'<span style="padding:6px 16px;border-radius:99px;background:{PETROL};color:#fff;font-size:25px;font-weight:700;white-space:nowrap">{a}</span>'
                   f'<span style="font-size:25px;font-weight:600;color:{DERIN};white-space:nowrap">{b}</span></div>' for a, b in m["mesafe"])


def olanaklar(m, satir_h):
    o = "".join(f'<div style="display:flex;align-items:center;gap:12px;height:{satir_h}px">{ikon(ik, 32, AQUA, 1.6)}'
                f'<span style="font-size:26px;font-weight:600;color:#fff;white-space:nowrap">{t}</span></div>' for ik, t in zip(OLANAK_IKON, m["olanak"]))
    fiyat_satiri = m["y_fiyat"].replace("<b>699.000 TL</b>", ltr("<b style='font-size:36px'>699.000 TL</b>"))
    return (f'<div style="font-size:23px;font-weight:700;letter-spacing:.04em;color:{AQUA};margin-bottom:6px">{m["icinde"]}</div>'
            f'<div style="display:grid;grid-template-columns:1fr 1fr;column-gap:24px">{o}</div>'
            f'<div style="margin-top:14px;padding-top:16px;border-top:2px solid rgba(146,209,223,.3);text-align:center;font-size:28px;font-weight:600;color:#fff">{fiyat_satiri}</div>')


def yasam(m, oran):
    w, h = BOYUT[oran]
    dikey = oran == "9x16"
    ust, son = ust_blok(m, m["y_ust"], m["y_baslik"], 250 if dikey else 30, 230, 54)
    zemin = (f'<img class="a" src="file://{KAYNAK_AVLU}" style="left:0;top:0;width:{w}px;height:{h}px;object-fit:cover;object-position:50% {"62%" if dikey else "66%"}">'
             f'<div class="a" style="left:0;top:0;width:{w}px;height:{h}px;background:linear-gradient(180deg,{KREM} 0,{KREM} {son - 70}px,rgba(242,249,251,0) {son + 120}px)"></div>')
    my = son + 24
    mes = f'<div class="a" style="right:50px;top:{my}px;display:flex;flex-direction:column;align-items:flex-start;gap:12px">{mesafeler(m)}</div>'
    if dikey:
        py = my + 3 * 66 + 2 * 12 + 26
        panel = (f'<div class="a" style="left:36px;right:36px;top:{py}px;padding:22px 30px 22px;border-radius:40px;background:rgba(6,47,69,.93);'
                 f'box-shadow:0 20px 50px rgba(4,40,58,.45)">{olanaklar(m, 50)}</div>')
        return zemin + ust + mes + panel + iletisim(m, 1292)
    py = h - 560
    panel = (f'<div class="a" style="left:0;top:{py}px;width:{w}px;height:{h - py}px;background:linear-gradient(180deg,rgba(4,40,58,0) 0,rgba(4,40,58,.86) 70px,{DERIN} 100%)"></div>'
             f'<div class="a" style="left:56px;right:56px;top:{py + 60}px">{olanaklar(m, 48)}</div>')
    return zemin + ust + mes + panel + iletisim(m, h - 150)


def sayfa(dil, kreatif, oran):
    m = METIN[dil]
    w, h = BOYUT[oran]
    css = open(os.path.join(FONTLAR, m["css"])).read().replace("{YOL}", "file://" + FONTLAR)
    govde = fiyat(m, oran) if kreatif == "1-fiyat" else yasam(m, oran)
    return f"""<!doctype html><html lang="{dil}" dir="rtl"><head><meta charset="utf-8"><style>
{css}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{w}px; height:{h}px; overflow:hidden; position:relative; background:{DERIN}; font-family:{m["font"]},sans-serif;
       -webkit-font-smoothing:antialiased; }}
.a {{ position:absolute; }}
b {{ font-weight:700; }}
</style></head><body>{govde}</body></html>"""


RENDER_JS = r"""
const fs = require("fs");
const { chromium } = require("playwright");
(async () => {
  const isler = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const t = await chromium.launch();
  for (const is of isler) {
    const s = await t.newPage({ viewport: { width: is.w, height: is.h }, deviceScaleFactor: 1 });
    await s.goto("file://" + is.html);
    await s.evaluate(() => document.fonts.ready);
    await s.waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth > 0));
    await s.screenshot({ path: is.png });
    await s.close();
  }
  await t.close();
})();
"""


def main():
    global KAYNAK_ANA, KAYNAK_AVLU
    os.makedirs(OUT, exist_ok=True)
    g = tempfile.mkdtemp(prefix="arfa-")
    KAYNAK_ANA = os.path.join(ROOT, "baski", "brosur-akordiyon-80x30", "kaynak", "ana-gorsel.jpg")      # pembesi alınmış proje görseli
    lg = Image.open(LOGO[7:])
    br.LOGO_ORAN = lg.height / lg.width
    KAYNAK_AVLU = os.path.join(g, "avlu.jpg")
    br.markaya_cek(Image.open(os.path.join(ROOT, "film-source", "higgsfield-kare", "04-avlu.jpg"))).save(KAYNAK_AVLU, quality=94)
    isler = []
    for dil in METIN:
        for kreatif in ("1-fiyat", "2-yasam"):
            for oran, (w, h) in BOYUT.items():
                ad = f"{dil}-{kreatif}-{oran}"
                hp = os.path.join(g, ad + ".html")
                open(hp, "w", encoding="utf-8").write(sayfa(dil, kreatif, oran))
                isler.append(dict(html=hp, png=os.path.join(g, ad + ".png"), w=w, h=h, ad=ad))
    jp, js = os.path.join(g, "is.json"), os.path.join(g, "render.cjs")
    json.dump(isler, open(jp, "w"))
    open(js, "w").write(RENDER_JS)
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", js, jp], check=True, env={**os.environ, "NODE_PATH": npm})
    kucuk = []
    for i in isler:
        im = Image.open(i["png"]).convert("RGB")
        yol = os.path.join(OUT, i["ad"] + ".jpg")
        im.save(yol, quality=92)
        kucuk.append(im.resize((round(im.width * 640 / im.height), 640)))
        print("  →", os.path.relpath(yol, ROOT), im.size)
    gen = sum(k.width for k in kucuk) + 10 * (len(kucuk) + 1)
    sheet = Image.new("RGB", (gen, 660), "white")
    x = 10
    for k in kucuk:
        sheet.paste(k, (x, 10))
        x += k.width + 10
    sheet.save(os.path.join(OUT, "onizleme.jpg"), quality=88)


if __name__ == "__main__":
    main()
