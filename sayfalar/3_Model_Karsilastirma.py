# -*- coding: utf-8 -*-
"""03 Model Karşılaştırma — altı modelin DOI-grup CV ve holdout başarımları."""
import streamlit as st

from lib import data, ui
from lib.ui import tr

cv = data.csv("model_comparison_groupkfold.csv").sort_values("R2_mean", ascending=False)
holdout = data.csv("model_comparison_holdout.csv")
abl = data.js("descriptor_ablation.json")
tune = data.js("tuning_best_params.json")

ui.page_header(
    "03 — Model Karşılaştırma · Tez Bölüm 3.9 ve 4.2",
    "Yarışı algoritma kazandırmıyor.",
    "Altı model aynı protokolle (aynı bölmeler, aynı 77 özellik, sabit hiperparametreler) karşılaştırıldı; "
    "hiçbir modele test verisine bakan ayar yapılmadı.",
)

NOT = {"CatBoost": "— seçilen model", "HistGBM": "— salt scikit-learn", "Ridge": "— doğrusal taban"}
AD = {"RandomForest": "Random Forest"}

left, right = st.columns(2, gap="medium")
with left, ui.card():
    ui.kicker("DOI-grup 5-kat CV — ana ölçüt", "R² ort. ± std · eksen 0–0,5", tone="ink")
    ui.bar_rows([
        dict(name=(f'<span style="color:var(--blue)">{AD.get(r.model, r.model)}</span>' if r.model == "CatBoost"
                   else AD.get(r.model, r.model)),
             sub=NOT.get(r.model, ""), value=r.R2_mean,
             value_str=(f'<span style="color:var(--blue)">{tr(r.R2_mean, 3)}</span>' if r.model == "CatBoost"
                        else tr(r.R2_mean, 3)),
             value_sub=f"±{tr(r.R2_std, 3)}", std=r.R2_std,
             tone="blue" if r.model == "CatBoost" else ("ink" if r.R2_mean > 0.39 else "mid"),
             bold=(r.model == "CatBoost"))
        for r in cv.itertuples()
    ], vmax=0.5)
    top = cv.iloc[0]; second = cv.iloc[1]; mae1 = cv.loc[cv["MAE_mean"].idxmin()]
    ui.text(f"İlk dört boosting modeli standart sapma mertebesinde iç içedir; CatBoost'un üstünlüğü "
            f"<strong>marjinaldir</strong>: eşleştirilmiş kat karşılaştırmasında CatBoost arşiv ortamında beş katın beşinde HistGBM'in "
            f"önündedir (ortalama fark ΔR² ≈ {tr(top.R2_mean - second.R2_mean, 4)}); aynı katlarda scikit-learn 1.9.1'in "
            "HistGBM'iyle beş katın dördünde öndedir ve fark 0,0013'e iner — fark küçük ve kütüphane sürümüne duyarlıdır (tez Bölüm 4.2). "
            f"Sıra ölçüte de bağlıdır: en yüksek ortalama R²'yi {top.model}, en düşük ortalama MAE'yi {mae1.model} verir "
            f"({tr(mae1.MAE_mean, 2)}; {top.model} {tr(top.MAE_mean, 2)}). Salt-scikit-learn "
            "HistGBM'in dış kütüphanelerle at başı gitmesi, kurulum-hafif tekrar üretim için önemlidir. "
            "Sıfır-bilgi tabanı (eğitim ortalaması) aynı protokolde R² ≈ 0,00 / MAE 4,32 verir.", mute=True)

with right:
    with ui.card():
        ui.kicker("Sayısal tablo", tone="ink")
        tab = cv.merge(holdout, on="model", suffixes=("_cv", "_holdout"))
        rows = [[AD.get(r.model, r.model), tr(r.R2_mean, 3), tr(r.R2_std, 3), tr(r.MAE_mean, 3),
                 tr(r.RMSE_mean, 3), tr(r.R2, 3), tr(r.MAE, 3)] for r in tab.itertuples()]
        ui.table(["Model", "CV R²", "± std", "CV MAE", "CV RMSE", "Hold. R²", "Hold. MAE"], rows,
                 right_cols=(1, 2, 3, 4, 5, 6), hi_row=0)
    with ui.card():
        ui.text(
            "<p><strong>Ayar duyarlılığı (Bölüm 4.8):</strong> grup-güvenli ızgara araması HistGBM'de varsayılandan "
            f"farklı bir yapılandırma seçti, ama ortalama R² değişmedi ({tr(tune['default_cv_r2'][0], 4)} → "
            f"{tr(tune['tuned_cv_r2'][0], 4)}). CatBoost'ta arama baştan kullanılan temel yapılandırmayı seçti; bu yüzden "
            "fark tanım gereği sıfırdır. Bu sonuç, denenen ızgaralarda başarımı ayardan çok <strong>veri "
            "yapısının</strong> sınırladığı yorumunu destekler.</p>"
            f"<p><strong>Fiziksel tanımlayıcı ablasyonu (Bölüm 4.9):</strong> Goldschmidt <em>t</em> / oktahedral "
            f"<em>μ</em> / Bartel <em>τ</em> eklemek başarımı artırmadı (Δ = +{tr(abl['delta_r2'], 4)}; "
            f"{tr(abl['descriptor_yok']['r2'], 4)} → {tr(abl['descriptor_var']['r2'], 4)}, kat gürültüsünün çok "
            "altında). Olası bir açıklama, ağaç modellerin benzer ilişkileri ham oranlardan yakalayabilmesidir; bu "
            "mekanizma doğrudan sınanmamıştır.</p>")

ui.text("<strong>Yol haritası:</strong> eğitim süresi / tahmin süresi / model boyutu bu koşularda kaydedilmediği "
        "için operasyonel maliyet (Pareto) görünümü henüz verilemiyor; pipeline'a enstrümantasyon eklendiğinde bu "
        "sayfaya R²–maliyet grafiği eklenecek.", mute=True)

ui.footer()
