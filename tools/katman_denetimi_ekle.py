# -*- coding: utf-8 -*-
"""Katman sirasi denetimli birincil aday listesini uygulama verisine ekler (tez Bolum 4.5).

Kullanim (uygulama kokunden):
    python tools/katman_denetimi_ekle.py [PIPELINE_REPO_YOLU]

Varsayilan pipeline yolu: ../perovskite-pce-ml
Ciktilar: data_app/candidates_katman.csv, data_app/katman_denetimi.json

Denetim pipeline'a v0.4.2 surumuyle girdi. Etiketleri, modeli ve aday puanlarini degistirmez;
bu yuzden data_app/ icindeki oteki dosyalar yeniden uretilmeden eklenebilir.
prepare_app_data.py de ayni islevi (ekle) cagirir.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

APP = Path(__file__).resolve().parents[1]
KEY = ["A", "B", "X", "arch", "ETL", "HTL"]
BAYRAKLAR = "outputs/candidates_full/candidates_katman_bayraklari.csv"
ATAMA = "outputs/candidates_full/primary_designation_katman.json"
MANIFEST = "outputs/manifests/manifest_aday_katman_denetimli_liste.json"


def _ozet(path):
    """sha256; satir sonu LF sayilir (Windows'ta git CRLF yazar, manifestteki ozetler LF icindir)."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _git(pipe, *args):
    return subprocess.run(["git", "-C", str(pipe), *args],
                          capture_output=True, text=True, check=True).stdout.strip()


def ekle(pipe, out):
    """Pipeline ciktilarini data_app/candidates.parquet ile esleyip iki dosyayi yazar."""
    beklenen = json.loads((pipe / MANIFEST).read_text(encoding="utf-8"))["output_hashes"]
    ozetler = {yol: _ozet(pipe / yol) for yol in (BAYRAKLAR, ATAMA)}
    for yol, ozet in ozetler.items():
        assert ozet == beklenen[yol], f"kosu-manifestindeki ozetle uyusmuyor: {yol}"

    atama = json.loads((pipe / ATAMA).read_text(encoding="utf-8"))
    kural, esik = atama["layer_order_rule"], atama["support_threshold_N"]
    b = pd.read_csv(pipe / BAYRAKLAR)
    b["birincil"] = b[f"destek_{kural}_N{esik}"]

    # ayni adaylar, ayni puanlar, ayni etiket destegi: yanlis hizalama sessizce gecemez
    aday = pd.read_parquet(out / "candidates.parquet")
    j = aday.merge(b, on=KEY, how="outer", suffixes=("", "_k"), validate="one_to_one", indicator=True)
    assert (j["_merge"] == "both").all() and len(j) == len(aday), "aday anahtarlari uyusmuyor"
    assert np.allclose(j["Predicted_PCE"], j["Predicted_PCE_k"], rtol=0, atol=1e-9), "aday puanlari farkli"
    assert (j["egitim_kayit_sayisi"] == j["egitim_kayit_sayisi_k"]).all(), "egitim kayit sayilari farkli"
    assert (j["uyumlu_N5"] == j[f"destek_etiket_N{esik}"]).all(), "etiket destegi farkli"
    assert b["birincil"].sum() == atama["n_primary_candidates"], "birincil liste sayisi farkli"
    assert not (b["birincil"] & ~b[f"destek_etiket_N{esik}"]).any(), "birincil liste etiket desteginin disina tasiyor"

    b[KEY + ["uyumlu_kayit", "celisen_kayit", "belirsiz_kayit", "birincil"]].to_csv(
        out / "candidates_katman.csv", index=False, lineterminator="\n")
    katman = {
        "kural": kural,
        "esik_N": esik,
        "n_aday": len(b),
        "n_etiket_destekli": int(b[f"destek_etiket_N{esik}"].sum()),
        "n_birincil": int(b["birincil"].sum()),
        "pipeline_surum": _git(pipe, "describe", "--tags", "--always", "--dirty"),
        "pipeline_git_commit": _git(pipe, "rev-parse", "HEAD"),
        "kaynak_sha256": ozetler,
    }
    with open(out / "katman_denetimi.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(katman, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"[katman] {katman['n_aday']} aday; etiket destekli {katman['n_etiket_destekli']}; "
          f"birincil {katman['n_birincil']} ({kural}); pipeline {katman['pipeline_surum']}")
    return katman


if __name__ == "__main__":
    ekle(Path(sys.argv[1]) if len(sys.argv) > 1 else APP.parent / "perovskite-pce-ml", APP / "data_app")
