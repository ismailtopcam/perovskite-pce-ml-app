# -*- coding: utf-8 -*-
"""Kullanım Rehberi — her ekranın ne gösterdiği, nasıl okunacağı; sözlük; sık sorulanlar."""
import streamlit as st

from lib import data, ui
from lib.ui import tr

meta = data.js("app_meta.json")
cand = data.candidates()
birincil = cand[cand["birincil"]]
train_max = float(data.js("features.json")["train_pce_max"])
HW90 = float(data.js("conformal.json")["marginal"]["90"]["half_width"])

ui.page_header(
    "Kullanım Rehberi · Uzman olmayan ziyaretçiler için",
    "Her ekran ne gösterir, nasıl okunur?",
    "Model, geçmiş literatürdeki on binlerce perovskit güneş hücresi kaydından verim (PCE) tahmin "
    "etmeyi öğrenir; tezin asıl katkısı bu tahminin <strong>dürüstçe nasıl ölçüleceğini</strong> "
    "göstermektir. Bu sayfa; her ekranın <em>ne gösterdiğini</em>, <em>nasıl okunması gerektiğini</em> ve "
    "<em>tezin hangi bölümüne dayandığını</em> açıklar.",
)

left, right = st.columns([7, 5], gap="medium")

with left:
    ui.list_rows([
        ("—", "Genel Bakış", "",
         "Tezin ana savı ve dört temel sayı; diğer tüm sayfalar bu sayıların nereden geldiğini açar."),
        ("01", "Veri Hattı", "· Bölüm 3.4–3.6, 4.1",
         f"{tr(meta['n_ham'], 0)} ham kaydın {tr(meta['n_temiz'], 0)} temiz kayda dönüşümü. Kayıt gezgininde bir "
         "kayda tıklayın; uygulama o kayda ne yapıldığını tek tek söyler (\"bant aralığı medyanla dolduruldu\", "
         "\"DOI grubu atandı\"…). Elenen kayıtlar sekmesi hattın kimseyi sessizce silmediğinin kanıtıdır: "
         f"{tr(meta['n_elenen'], 0)} kaydın her birinin eleme nedeni yazılıdır. Veri temizliği burada camdan bir kutudur."),
        ("02", "Doğrulama Deneyleri", "· Bölüm 3.13, 4.3",
         "Merkez bulgu: aynı veri ve aynı modelle yalnızca değerlendirme kararları değiştirildiğinde skor "
         "nasıl değişir? Rastgele bölme skoru 0,481'e çıkarır (kardeş-cihaz sızıntısından gelen iyimserlik); "
         "+Voc/Jsc/FF 0,937 yapar (cevabı içeren değişkenlerden kopyalama). Yayına göre gruplama bildirmeyen "
         "çalışmalardaki 0,70–0,75 değerleri başka alt küme ve özelliklerle elde edilmiştir; 0,410 ile "
         "<strong>doğrudan kıyaslanamaz</strong> (Bölüm 5.5)."),
        ("03", "Model Karşılaştırma", "· Bölüm 3.9, 4.2",
         "Altı algoritma (CatBoost, HistGBM, XGBoost, LightGBM, Random Forest, Ridge) aynı kurallarla yarışır. "
         "İlk dört çubuğun neredeyse eşit olması sayfanın asıl mesajıdır: raporlanan başarım, bu dört gradyan "
         "artırma modeli arasındaki seçimden çok <strong>doğrulama ve özellik kararlarına</strong> bağlıdır. "
         "CatBoost'un farkı katlar arası standart sapmanın altındadır."),
        ("04", "Tahmin Aracı", "· Bölüm 3.12, 4.10",
         "Kendi sanal hücre tarifinizi kurup modelden tahmin alın. Üç şeye birden bakın: tahmini PCE (tek "
         f"sayı, tek başına yanıltıcı); %90 aralık (yaklaşık ±{tr(HW90, 1)} puan; genişliği geçmiş test kayıtlarındaki "
         "tahmin hatalarının büyüklüğünü yansıtır); eğitim-uzayına uzaklık uyarısı (tarif eğitim verisinin yoğun "
         "bölgesinin dışındaysa uygulama turuncu kutuyla uyarır). Seçilen mimari–ETL–HTL üçlüsünün eğitim desteği "
         "de yazılır. SHAP satırları bu tahmini neyin yükseltip düşürdüğünü gösterir. "
         "<strong>Hiçbir çıktı deneysel doğrulama yerine geçmez.</strong>"),
        ("05", "Gerçek – Tahmin", "· Bölüm 4.7",
         f"Modelin eğitimde hiç görmediği {tr(meta['n_holdout'], 0)} kayıtta (holdout) tahminlerle gerçek "
         "ölçümlerin karşılaştırması. En isabetli / tipik / en hatalı kayıtlarla gezin; \"Model nerede "
         "yanılıyor?\" hatanın malzeme bölgelerine göre nasıl değiştiğini gösterir. En büyük sapmalar iki uçta "
         "toplanır: iç mekân aydınlatmasında ölçülen %30 üzeri kayıtlar ve çok düşük PCE raporlanan cihazlar."),
        ("06", "Aday Tarayıcı", "· Bölüm 3.12, 4.5, 4.10",
         f"Modelin puanladığı {tr(len(cand), 0)} hipotetik yapılandırma; her biri tahmin, belirsizlik aralığı ve eğitim "
         f"desteğiyle. Sayfa birincil listeyle açılır: eğitim desteği ve katman sırası denetiminden geçen "
         f"{tr(len(birincil), 0)} aday. En yüksek tahmin bu listede {tr(birincil['Predicted_PCE'].max(), 2)}, filtresiz "
         f"uzayda {tr(cand['Predicted_PCE'].max(), 2)} olur. İkisi de eğitimdeki en yüksek kaydın ({tr(train_max, 1)}; iç "
         "mekân ölçümü) çok altındadır. Adayların hiçbiri bu çalışmada üretilip ölçülmemiştir. Liste <strong>bilinen "
         "yüksek verim bölgesinin yeniden bulunmasıdır</strong>; deneysel taramayı daraltmaya yarar."),
        ("07", "DOI Gezgini", "· Bölüm 3.8, 5.7",
         "Verinin yayın (DOI) düzeyindeki yapısı ve tezin en kritik kuralı: aynı kanonik DOI anahtarını taşıyan "
         "kayıtlar asla eğitim ile testin ikisine birden düşmez. Bir yayın seçin; uygulama eğitimde mi "
         "holdout'ta mı olduğunu rozetle söyler. Grup anahtarının kendisinin nasıl denetlendiği "
         "(44 çift-varyantlı DOI bulgusu dâhil) de burada anlatılır."),
        ("08", "Pipeline & Provenans", "· Bölüm 3.15",
         "Yazılım mühendisliği katmanı: her aşamanın kaydettiği koşu-manifestleri (hangi seed, hangi paket "
         "sürümleri, hangi metrikler), akış diyagramı ve bağımsız denetim özetleri. \"Bu sayılar tekrar "
         "üretilebilir mi?\" sorusunun cevabı: manifestlerin tamamı aynı ortamı gösterir ve uygulamadaki her "
         "veri dosyası pipeline'dan deterministik olarak türetilir."),
        ("09", "Sayıların Evrimi", "· Bölüm 3.15, 5.7, 5.8",
         "ICRAS 2026 bildirisindeki sayıların (ham DOI anahtarlı v0.3.x) tezdeki sayılarla (kanonik DOI anahtarlı "
         "v0.4.0) karşılaştırması. 44 DOI yazım varyantının birleştirilmesi kat sınırını aşan kayıtları sıfırladı; "
         "CV R² 0,413'ten 0,410'a indi. Farklar katlar arası standart sapmanın altında kalır ve nitel sonuçları "
         "değiştirmez. Sürüm zinciri ile sonradan eklenen denetimler de bu sayfadadır."),
    ], numbered=True)

    with ui.card():
        ui.kicker("Sık sorulanlar", tone="ink")
        ui.text(
            "<p><strong>R² = 0,410 düşük değil mi?</strong> Tek başına bakıldığında mütevazı görünür; ama bu değer "
            "eğitimden kanonik DOI anahtarı düzeyinde ayrık tutulan yayınlara genellemeyi ölçer ve tez, aynı "
            "reçetenin farklı yayınlardaki saçılımından yaklaşık bir tavan kestirir: kullanılan özellik kümesi için "
            "R² ≈ 0,52 (hesap varsayımına göre 0,52–0,81; Bölüm 5.1). Bu tavan kesin bir sınır değildir. "
            "0,410 \"kötü bir model\" değil; grup-güvenli protokolle ölçülmüş bir değerdir. Daha yüksek görünen "
            "skorların nasıl üretildiğini 02'de kendiniz deneyebilirsiniz.</p>"
            "<p><strong>Tahmin Aracı'ndaki sonuca ne kadar güvenebilirim?</strong> Üç göstergeyi birlikte okuyun: "
            "aralık genişliği, eğitim-uzayına uzaklık uyarısı ve SHAP açıklaması. Sonuç bir "
            "<strong>önceliklendirme</strong> çıktısıdır: hangi tarifin denenmeye değer olduğuna dair veri-destekli "
            "bir işaret; laboratuvar doğrulamasının yerine geçmez.</p>"
            "<p><strong>Sayılar tezle birebir aynı mı?</strong> Evet. Uygulamanın tüm veri dosyaları tezin kod "
            "deposundan (<span class='m-mono'>perovskite-pce-ml-thesis</span>) deterministik olarak üretilir; üretim "
            "betiği bölmeleri yeniden kurup bilinen değerlerle doğrular, uyuşmazlıkta durur. Model ve ana sonuçlar "
            "v0.4.0 sürümünden, birincil aday listesi v0.4.2 sürümünden gelir. 08 Provenans hangi commit'lerden "
            "üretildiğini gösterir.</p>"
        )

with right:
    ui.kicker("Küçük sözlük", tone="ink")
    ui.list_rows([
        ("PCE", "Güç dönüşüm verimi: hücrenin ışığı elektriğe çevirme yüzdesi."),
        ("R²", "Modelin, verimdeki farklılıkların ne kadarını açıkladığı (1 = mükemmel, 0 = ortalamayı "
               "söylemekten farksız). 0,410 ≈ farklılıkların %41'i."),
        ("MAE / RMSE", "Ortalama tahmin hatası (PCE puanı); RMSE büyük hataları daha çok cezalandırır."),
        ("Holdout", "Eğitime alınmayan, yalnızca sınavda kullanılan kayıtlar (%20); ayrım kanonik DOI "
                    "anahtarı düzeyinde."),
        ("Veri sızıntısı", "Cevabın bir kopyasının soruya karışması; skoru gerçek dışı şişirir."),
        ("DOI-grup bölme", "Aynı kanonik DOI anahtarını taşıyan tüm kayıtları aynı tarafta (ya eğitim ya "
                           "test) tutan bölme; kardeş-cihaz sızıntısını büyük ölçüde azaltır."),
        ("Conformal aralık", "Tekrarlı kullanımda gerçek değeri nominal %90 sıklıkla kapsamayı hedefleyen, "
                             "dağılım-varsayımsız yöntem; tek tahmine olasılık garantisi vermez. Tezde "
                             "DOI-grup-güvenli kalibre edilmiştir."),
        ("SHAP", "Bir tahmini, özelliklerin katkılarına adilce bölüştüren açıklanabilirlik yöntemi "
                 "(nedensellik değil, ilişki)."),
        ("Eğitim-uzayına uzaklık", "Tarifin, modelin gördüğü veriye benzerliği; güven skoru değil, yoğunluk "
                                   "bilgisi."),
        ("Koşu-manifesti", "Her aşamanın seed + paket sürümü + metrik kaydı; tekrar üretilebilirliğin makbuzu."),
    ])

ui.footer()
