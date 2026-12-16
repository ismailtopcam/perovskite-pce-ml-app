# -*- coding: utf-8 -*-
"""06 Aday Tarayıcı — 756 aday kompozisyonun aralıklı ve eğitim-uzayı bilgili keşfi."""
import numpy as np
import plotly.express as px
import streamlit as st

from lib import data, ui
from lib.ui import tr, INK, ACC, BLUE, N600

cand = data.candidates()
conf = data.js("conformal.json")
scr = data.js("screening_metadata.json")
katman = data.js("katman_denetimi.json")
enr = data.csv("enrichment.csv")
thr = float(conf["applicability_domain"]["threshold"])
n_destek = int(cand["uyumlu_N5"].sum())
n_birincil = int(cand["birincil"].sum())
n_ici = int(cand["alan_ici"].sum())
top_all = cand.sort_values("Predicted_PCE", ascending=False).iloc[0]
prim = cand[cand["birincil"]].sort_values("Predicted_PCE", ascending=False)
top = prim.iloc[0]
tc = conf["top_candidate"]
hw_top = float(conf["marginal"]["90"]["half_width"])
# Birincil liste: üçlünün desteği yalnız katman sırası mimari etiketiyle uyumlu kayıtlardan sayılır (tez Bölüm 4.5).
BIRINCIL, CELISKILI, DESTEKSIZ = "birincil liste", "destek ≥5, katman sırası çelişkili", "destek < 5"
cand = cand.assign(destek=np.select([cand["birincil"], cand["uyumlu_N5"]], [BIRINCIL, CELISKILI], DESTEKSIZ))
n_elenen_uclu = len(cand[cand["destek"] == CELISKILI].drop_duplicates(["arch", "ETL", "HTL"]))
zeng = enr[(enr["esik"] == scr.get("gains_threshold", 18)) & (enr["k_frac"] == 0.05)]
zeng = float(zeng["zenginlestirme"].iloc[0]) if len(zeng) else None
# Eğitim bölmesinin en yüksek PCE'si (33,0; iç mekân aydınlatması, tez Bölüm 3.4). Temiz verinin tamamındaki
# 34,8 holdout'taki bir kayda aittir; adayları puanlayan model onu görmemiştir.
train_max = float(data.js("features.json")["train_pce_max"])
tavan_all, tavan_prim = float(top_all["Predicted_PCE"]), float(top["Predicted_PCE"])
if round(tavan_all, 2) == round(tavan_prim, 2):
    tavan_etki = "tavanı değiştirmez"
else:
    tavan_etki = (f"tavanı {tr(tavan_all, 2)} yerine {tr(tavan_prim, 2)} yapar — filtresiz listenin tepesi "
                  "eğitimde hiç görülmemiş bir üçlüye aittir")

ui.page_header(
    "06 — Aday Kompozisyon Tarayıcı · Tez Bölüm 3.12, 4.5 ve 4.10",
    "756 aday, dürüst uyarılarla.",
    "756 aday = 7×2×3×2×3×3 kontrollü eksen çarpımı; her adaya nominal %90 belirsizlik aralığı, eğitim-verisi "
    "desteği, katman sırası denetimi ve eğitim-uzayına uzaklık bilgisi eşlik eder.",
)

ui.stats([
    ("Aday", tr(len(cand), 0), "çözücü DMF; DMSO'ya sabit"),
    ("Birincil liste", tr(n_birincil, 0),
     f"mimari–ETL–HTL üçlüsü eğitimde ≥5 kayıt ({n_destek} aday) ve katman sırası etiketle uyumlu", "blue"),
    ("En yüksek tahmin", tr(float(top["Predicted_PCE"]), 2),
     f"birincil liste; filtresiz {tr(tavan_all, 2)}. Eğitim bölmesindeki en yüksek kayıt ({tr(train_max, 1)}) iç mekân "
     "aydınlatmasında ölçülmüştür"),
    ("Sıralama korelasyonu", f"ρ {tr(scr['spearman'], 3)}",
     "geçmiş test kayıtlarında (holdout) Spearman" + (f"; ilk %5'te {tr(zeng, 1)}× zenginleşme" if zeng else "")),
])

left, right = st.columns(2, gap="medium")
with left:
    with ui.card():
        ui.kicker("En yüksek tahminli aday", "birincil liste: eğitim desteği ≥5, katman sırası denetimli", tone="ink")
        st.html(
            '<div style="display:flex; justify-content:space-between; align-items:baseline; gap:12px; flex-wrap:wrap; '
            'padding-bottom:10px; border-bottom:1px solid var(--n200)">'
            f'<span style="font-family:var(--hfont); font-weight:600; font-size:19px">{ui.esc(top["A"])} · {ui.esc(top["B"])} · '
            f'{ui.esc(top["X"])} · {ui.esc(top["arch"])}</span>'
            f'<span class="m-chip">sıra 01 / {len(prim)}</span></div>'
            '<div class="m-stats noborder" style="margin-top:12px">'
            f'<div><div class="l">Tahmini PCE</div><div class="v" style="color:var(--blue)">{tr(top["Predicted_PCE"], 2)}</div></div>'
            f'<div><div class="l">Marjinal %90</div><div class="v">{tr(top["marginal90_low"], 1)} – {tr(top["marginal90_high"], 1)}</div></div>'
            f'<div><div class="l">Eğitim desteği</div><div class="v">{tr(int(top["egitim_kayit_sayisi"]), 0)} <small>kayıt</small></div></div>'
            '</div>'
            f'<div class="m-mute" style="margin-top:10px">ETL {ui.esc(top["ETL"])} · HTL {ui.esc(top["HTL"])} · '
            f'katman sırası uyumlu kayıt {tr(int(top["uyumlu_kayit"]), 0)} · '
            f'eğitim-uzayı uzaklığı {tr(top["knn_uzaklik"], 2)}. Filtresiz sıralamanın tepesi ({tr(float(top_all["Predicted_PCE"]), 2)}; '
            f'{ui.esc(top_all["arch"])}, {ui.esc(top_all["ETL"])}, {ui.esc(top_all["HTL"])}) eğitimde hiç görülmemiş bir üçlüye aittir (tez Bölüm 4.5).</div>'
        )

    with ui.card():
        ui.kicker("Filtreler", tone="ink")
        min_pce = st.slider("Min. tahmini PCE", 8.0, 18.0, 12.0, 0.5)
        adet = {"Birincil": n_birincil, "Üçlü desteği ≥5": n_destek, "Tümü": len(cand)}
        liste = st.segmented_control(
            "Liste", list(adet), default="Birincil", format_func=lambda k: f"{k} ({adet[k]})",
            help="Birincil: adayın mimari–ETL–HTL üçlüsü eğitim verisinde, katman sırası mimari etiketiyle uyumlu en az "
                 "5 kayıtta görülmüştür (tez Bölüm 4.5). Üçlü desteği ≥5: kayıtlar yalnız etikete göre sayılır. Model, "
                 "hiç görmediği bir kombinasyonun katman etkileşimini öğrenmiş olamaz.")
        liste = liste or "Birincil"
        f3, f4, f5 = st.columns(3)
        a_sel = f3.multiselect("A-site", sorted(cand["A"].unique()), placeholder="Tümü")
        b_sel = f4.multiselect("B-site", sorted(cand["B"].unique()), placeholder="Tümü")
        arch_sel = f5.multiselect("Mimari", sorted(cand["arch"].unique()), placeholder="Tümü")

with right, ui.card():
    ui.kicker("Bu sayfayı dürüst okumak", tone="ink")
    ad = conf["applicability_domain"]
    ui.text(
        f"<p><strong>Tavan {tr(tavan_all, 2)} (birincil listede {tr(tavan_prim, 2)}):</strong> aday tahminleri eğitim "
        f"bölmesindeki en yüksek kayda ({tr(train_max, 1)}) yaklaşmaz. O kayıt iç mekân aydınlatmasında ölçülmüştür; "
        "standart koşuldaki verimlerle doğrudan karşılaştırılamaz (tez Bölüm 3.4). Tavanı dört etken birlikte "
        "belirler: yerleşik reçetelerle sınırlı aday uzayı, ağaç tabanlı modelin eğitim dağılımı dışına güvenilir "
        "ekstrapolasyon yapamaması, bant aralığı ile tavlamanın veri kümesi medyanına sabitlenmesi ve verinin zaman "
        "kapsamı. Liste <strong>bilinen yüksek verim bölgesinin yeniden bulunmasıdır</strong>; yeni bir keşif vaat "
        "etmez (tez Bölüm 5.4).</p>"
        f"<p><strong>Eğitim desteği:</strong> filtresiz ilk 30'a hâkim bazı (mimari, ETL, HTL) üçlüleri eğitimde hiç "
        f"görülmemiştir. En az 5 kayıt eşiği {len(cand)} adaydan {n_destek} adayı bırakır ve {tavan_etki}.</p>"
        "<p><strong>Katman sırası:</strong> veri tabanında mimari etiketi ile hücre yığınının sırası her kayıtta "
        f"uyuşmaz. Destekli {n_elenen_uclu} üçlüde etiketle uyumlu kayıt sayısı 5'in altındadır. Bu üçlüler çıkınca "
        f"birincil liste {n_birincil} aday olur ve en yüksek tahmin değişmez. Düzeltme, önceki listenin sonuçları "
        "görüldükten sonra yapılmıştır; modeli ve aday puanlarını değiştirmez (tez Bölüm 4.5; pipeline "
        f"{ui.esc(katman['pipeline_surum'])}).</p>"
        "<p><strong>Ölçülen ile tahmin edilen:</strong> sıralama korelasyonu ve zenginleşme, ölçülen PCE değeri bilinen "
        f"{tr(scr['n_test'], 0)} geçmiş test kaydında hesaplanmıştır. Adayların hiçbiri bu çalışmada üretilip "
        "ölçülmemiştir; puanları model tahminidir (tez Bölüm 4.6).</p>"
        f"<p><strong>Uzaklık ≠ güven:</strong> adayların yalnızca {tr(n_ici, 0)} tanesi eğitim-uzayı eşiğinin "
        "içindedir (sabit medyan varsayımları yüzünden beklenen bir durum). Üstelik tez, bu mesafenin holdout'ta "
        f"hata düzeyini <strong>ayırt etmediğini</strong> göstermiştir (MAE {tr(ad['mae_inside'], 2)}'e karşı "
        f"{tr(ad['mae_outside'], 2)}; Bölüm 4.10). Bu sütunu adayın veri yoğunluğu bilgisi olarak okuyun; güven "
        "skoru sayılmaz.</p>"
        "<p>Adaylar holdout dağılımından gelmediği için aralıklar kesin %90 garantisi değildir.</p>")

m = cand["Predicted_PCE"] >= min_pce
if a_sel: m &= cand["A"].isin(a_sel)
if b_sel: m &= cand["B"].isin(b_sel)
if arch_sel: m &= cand["arch"].isin(arch_sel)
if liste == "Birincil": m &= cand["birincil"]
elif liste == "Üçlü desteği ≥5": m &= cand["uyumlu_N5"]
sub = cand[m].sort_values("Predicted_PCE", ascending=False)

ui.kicker(f"{tr(len(sub), 0)} / {len(cand)} aday eşleşti",
          f"birincil liste: {tr(n_birincil, 0)}; üçlü desteği ≥5: {tr(n_destek, 0)}; eğitim-uzayı eşiği içinde: "
          f"{tr(n_ici, 0)}",
          tone="ink")
view = sub[["A", "B", "X", "arch", "ETL", "HTL", "Predicted_PCE", "marginal90_low", "marginal90_high",
            "egitim_kayit_sayisi", "uyumlu_kayit", "birincil", "knn_uzaklik", "alan_ici"]].rename(columns={
    "arch": "Mimari", "Predicted_PCE": "Tahmini PCE", "marginal90_low": "%90 alt", "marginal90_high": "%90 üst",
    "egitim_kayit_sayisi": "Eğitim desteği (üçlü)", "uyumlu_kayit": "Uyumlu kayıt", "birincil": "Birincil?",
    "knn_uzaklik": "Eğitim-uzayı uzaklığı", "alan_ici": "Eşik içi?"})
st.dataframe(view, hide_index=True, width="stretch", height=380,
             column_config={c: st.column_config.NumberColumn(c, format="%.2f")
                            for c in ["Tahmini PCE", "%90 alt", "%90 üst", "Eğitim-uzayı uzaklığı"]}
             | {"Uyumlu kayıt": st.column_config.NumberColumn(
                 "Uyumlu kayıt", help="Yığın dizilimi mimari etiketiyle uyumlu eğitim kaydı sayısı (tez Bölüm 4.5)")})

# Birincil liste en son çizilir ki üstte kalsın; gösterge sırası bu yüzden ters okunur.
# Gösterge eksenin altındadır: telefonda birden çok satıra inince noktaların üstüne binmez.
fig = px.scatter(cand, x="knn_uzaklik", y="Predicted_PCE", color="destek", symbol="destek",
                 category_orders={"destek": [DESTEKSIZ, CELISKILI, BIRINCIL]},
                 color_discrete_map={BIRINCIL: BLUE, CELISKILI: ACC, DESTEKSIZ: N600},
                 symbol_map={BIRINCIL: "circle", CELISKILI: "diamond", DESTEKSIZ: "circle-open"},
                 labels={"knn_uzaklik": "Eğitim-uzayına kNN uzaklığı", "Predicted_PCE": "Tahmini PCE",
                         "destek": ""},
                 hover_data=["A", "B", "X", "arch", "ETL", "HTL"])
fig.add_vline(x=thr, line_dash="dash", line_color=INK, annotation_text=f"AD eşiği {tr(thr, 2)}")
fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.2, x=0, traceorder="reversed"))
ui.chart(fig, height=420, title=f"Tahmin – eğitim-uzayına yakınlık ({len(cand)} aday)")

ui.sci_limit_box()
ui.footer()
