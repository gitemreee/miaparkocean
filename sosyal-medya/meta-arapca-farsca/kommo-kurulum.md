# Kommo kurulumu — Arapça ve Farsça otomatik cevap

Meta'da Arapça ve Farsça reklamlar WhatsApp'a yönlendiriyor. Bu reklamlardan gelen kişinin mesaj kutusuna hazır bir mesaj düşüyor:

- Arapça: `مرحباً، أريد معلومات عن شقق MİA PARK OCEAN.`
- Farsça: `سلام، می‌خواهم درباره آپارتمان‌های MİA PARK OCEAN اطلاعات بگیرم.`

Kommo bu mesajın diline bakıp Arapça yazana Arapça, Farsça yazana Farsça cevap vermeli. Türkçe yazanlar için mevcut akış aynen kalmalı.

**Dil nasıl ayırt edilir:** Farsçada Arapçada olmayan harfler var: `پ چ ژ گ` ve Farsça `ی` (Arapça `ي` değil). Mesajda bunlardan biri geçiyorsa Farsça, geçmiyor ama Arap harfi (`ا`) geçiyorsa Arapça, ikisi de yoksa Türkçe akışa devam.

---

## Chrome'daki Claude'a yapıştırılacak talimat

> Kommo hesabımda (WhatsApp bağlı) bir Salesbot düzenlemesi yapmanı istiyorum. Önce mevcut Salesbot'ları ve WhatsApp'tan gelen yeni mesajlarda çalışan akışı incele ve bana özetle; hiçbir şeyi silme, mevcut Türkçe akışı bozma. Değişikliği kaydetmeden önce bana göster.
>
> Amaç: WhatsApp'tan gelen ilk mesaj Farsça ise Farsça, Arapça ise Arapça cevap verilsin; diğer durumlarda mevcut (Türkçe) akış aynen devam etsin.
>
> 1. Gelen mesajlar için çalışan Salesbot'un en başına bir koşul (Condition) adımı ekle:
>    - Mesaj metni `پ`, `چ`, `ژ`, `گ` veya `ی` harflerinden birini içeriyorsa → **Farsça kolu**
>    - Değilse, mesaj metni `ا` harfini içeriyorsa → **Arapça kolu**
>    - Hiçbiri değilse → mevcut Türkçe akışa devam
>    (Kommo'da tek koşulda birden fazla "içerir" değeri yoksa her harf için ayrı "veya" koşulu kullan.)
> 2. Farsça kolu: lead'e `Farsça` ve `Meta-FA` etiketlerini ekle, aşağıdaki **Farsça karşılama** mesajını gönder.
> 3. Arapça kolu: lead'e `Arapça` ve `Meta-AR` etiketlerini ekle, aşağıdaki **Arapça karşılama** mesajını gönder.
> 4. Kişinin cevabından sonra bot başka bir şey göndermesin; lead satış ekibine kalsın. Mümkünse bu lead'lere "Yabancı müşteri – yeni" gibi bir aşama ya da görev ekle.
> 5. Aşağıdaki hazır cevapları (Templates / Hazır yanıtlar) Arapça ve Farsça olarak ekle.
>
> Metinleri olduğu gibi kullan, değiştirme.

---

## Karşılama mesajları

### Arapça karşılama

```
مرحباً بكم في MİA PARK OCEAN 🌊
شكراً لتواصلكم معنا. هذه أسعارنا الحالية:

• استوديو 1+0: دفعة أولى 699.000 ليرة تركية، القسط الشهري 29.900 ليرة
• شقة 1+1: دفعة أولى 999.000 ليرة تركية، القسط الشهري 39.900 ليرة
• دوبلكس 2+1 مع حديقة: دفعة أولى 2.000.000 ليرة تركية، القسط الشهري 50.000 ليرة

أقساط ثابتة لمدة 60 شهراً، بدون بنك وبدون فوائد وبدون كفيل.

أي نوع من الشقق يهمكم؟ وما هو الوقت المناسب للتواصل معكم؟
```

### Farsça karşılama

```
به MİA PARK OCEAN خوش آمدید 🌊
از پیام شما سپاسگزاریم. قیمت‌های فعلی ما:

• استودیو 1+0: پیش‌پرداخت 699.000 لیر، قسط ماهانه 29.900 لیر
• آپارتمان 1+1: پیش‌پرداخت 999.000 لیر، قسط ماهانه 39.900 لیر
• دوبلکس 2+1 با حیاط: پیش‌پرداخت 2.000.000 لیر، قسط ماهانه 50.000 لیر

اقساط ثابت ۶۰ ماهه، بدون بانک، بدون بهره و بدون ضامن.

به کدام نوع آپارتمان علاقه دارید؟ و چه زمانی برای تماس با شما مناسب است؟
```

---

## Hazır cevaplar

| Konu | Arapça | Farsça |
|---|---|---|
| Konum | 📍 المشروع في منطقة MİA في إزميت: دقيقتان إلى البحر وإلى 41 Burda AVM و İzmit Outlet، و5 دقائق إلى وسط المدينة ومستشفى المدينة. | 📍 پروژه در منطقه MİA ازمیت است: ۲ دقیقه تا ساحل و مرکز خرید 41 Burda و İzmit Outlet، ۵ دقیقه تا مرکز شهر و بیمارستان شهر. |
| Sosyal alanlar | 🏊 داخل المجمع: مسبح داخلي نصف أولمبي، صالة رياضية، ساونا، حمام تركي، حديقة ألعاب للأطفال، مواقف سيارات مغلقة وأمن على مدار الساعة. | 🏊 در داخل مجموعه: استخر سرپوشیده نیمه‌المپیک، باشگاه بدنسازی، سونا، حمام ترکی، زمین بازی کودکان، پارکینگ سرپوشیده و نگهبانی ۲۴ ساعته. |
| Ödeme | 💳 تدفعون الدفعة الأولى، والباقي على 60 قسطاً شهرياً ثابتاً. بدون بنك، بدون فوائد، بدون كفيل وبدون دفعات إضافية. | 💳 پیش‌پرداخت را می‌پردازید و باقی مبلغ در ۶۰ قسط ماهانه ثابت. بدون بانک، بدون بهره، بدون ضامن و بدون پرداخت میانی. |
| Randevu | يسعدنا استقبالكم في مكتب المبيعات أو في موقع المشروع. ما هو اليوم والوقت المناسبان لكم؟ | خوشحال می‌شویم شما را در دفتر فروش یا محل پروژه ببینیم. چه روز و ساعتی برایتان مناسب است؟ |
| Satış ofisi | 📍 مكتب المبيعات: Ömerağa Mah. Abdurrahman Yüksel Cad. Bana Bak Ap. No:15/4 İzmit / Kocaeli · ☎️ 444 10 58 | 📍 دفتر فروش: Ömerağa Mah. Abdurrahman Yüksel Cad. Bana Bak Ap. No:15/4 İzmit / Kocaeli · ☎️ 444 10 58 |

---

## Notlar

- Karşılama mesajında "danışmanımız Arapça/Farsça dönecek" gibi bir söz yok. Bu dillerde konuşan biri ekipte olursa eklenebilir.
- Metinleri yayından önce anadili olan birine okutmanız iyi olur.
- Meta tarafı: `AR | Arapça | …` ve `FA | Farsça | …` reklam setleri (günlük 1.000'er TL) Kommo hazır olana kadar duraklatılmış durumda.
