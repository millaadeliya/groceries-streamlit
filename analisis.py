"""Logika data: muat, preprocessing, ARM (Apriori), dan rekomendasi hibrida.

Semua fungsi di sini murni (tanpa Streamlit) sehingga mudah diuji.
"""
from __future__ import annotations

import math
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ID_SPREADSHEET = "1H-WhoB9IP2HuKsDvj7-iDnsoQ-IMvd5yNYSJwSZwRRQ"
GID_MENTAH = 0
URL_CSV = f"https://docs.google.com/spreadsheets/d/{ID_SPREADSHEET}/export?format=csv&gid={GID_MENTAH}"
CSV_CADANGAN = Path(__file__).parent / "data" / "groceries_mentah.csv"
KOLOM_WAJIB = ["Member_number", "Date", "itemDescription"]

MIN_SUPPORT, MIN_CONF, MIN_LIFT, TAU = 0.001, 0.10, 1.0, 0.25


# ----------------------------------------------------------------- MUAT DATA
def parse_tanggal(s: pd.Series) -> pd.Series:
    """Kenali YYYY-MM-DD, DD-MM-YYYY, dan DD/MM/YYYY (per baris)."""
    teks = s.astype("string").str.strip().str.slice(0, 10)
    hasil = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        kosong = hasil.isna()
        if not kosong.any():
            break
        hasil[kosong] = pd.to_datetime(teks[kosong], format=fmt, errors="coerce")
    return hasil


def baca_csv(sumber) -> pd.DataFrame:
    df = pd.read_csv(sumber)
    kurang = [k for k in KOLOM_WAJIB if k not in df.columns]
    if kurang:
        raise ValueError(f"Kolom tidak ditemukan: {', '.join(kurang)}")
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")].dropna(how="all")
    df["Date"] = parse_tanggal(df["Date"])
    return df.reset_index(drop=True)


# ------------------------------------------------------------- PREPROCESSING
def siapkan_paket(df: pd.DataFrame) -> dict:
    """Bersihkan data lalu bagi sesi 80:20 menurut waktu."""
    b = df.dropna(subset=KOLOM_WAJIB).copy()
    b["Member_number"] = b["Member_number"].astype(int)
    b["itemDescription"] = b["itemDescription"].astype(str).str.strip().str.lower()
    b = b[b["itemDescription"] != ""]
    n_sebelum = len(b)
    b = b.drop_duplicates()
    n_duplikat = n_sebelum - len(b)
    if "jumlah" not in b.columns:
        b["jumlah"] = 1
    b = b.sort_values("Date", kind="stable").reset_index(drop=True)

    sesi = (
        b[["Member_number", "Date"]].drop_duplicates()
        .sort_values(["Date", "Member_number"], kind="stable").reset_index(drop=True)
    )
    n_train = max(1, math.floor(0.8 * len(sesi)))
    sesi["latih"] = np.arange(len(sesi)) < n_train
    latih = b.merge(sesi, on=["Member_number", "Date"], how="left")["latih"].to_numpy()
    return {
        "mentah": df,
        "bersih": b,
        "train": b[latih].reset_index(drop=True),
        "test": b[~latih].reset_index(drop=True),
        "n_sesi": len(sesi),
        "n_train": n_train,
        "n_test": len(sesi) - n_train,
        "n_duplikat": n_duplikat,
        "n_kosong": int(df[KOLOM_WAJIB].isna().sum().sum()),
        "cutoff": sesi["Date"].iloc[n_train - 1],
    }


def id_sesi(df: pd.DataFrame) -> pd.Series:
    return df["Member_number"].astype(str) + "_" + df["Date"].dt.strftime("%Y-%m-%d")


def matriks_keranjang(df: pd.DataFrame) -> pd.DataFrame:
    """Matriks biner sesi x produk."""
    sesi, nama_sesi = pd.factorize(id_sesi(df))
    produk = sorted(df["itemDescription"].unique())
    kolom = df["itemDescription"].map({p: i for i, p in enumerate(produk)}).to_numpy()
    m = np.zeros((len(nama_sesi), len(produk)), dtype=np.uint8)
    m[sesi, kolom] = 1
    return pd.DataFrame(m, index=pd.Index(nama_sesi, name="Sesi_ID"), columns=produk)


# ----------------------------------------------------------------------- ARM
def _hitung(m: np.ndarray, idx: tuple) -> int:
    return int(m[:, list(idx)].all(axis=1).sum())


def hitung_arm(train: pd.DataFrame, test: pd.DataFrame) -> dict:
    """Apriori (maks. 3 item) pada data latih, lalu uji ulang pada data uji."""
    mt = matriks_keranjang(train)
    produk = list(mt.columns)
    a = mt.to_numpy(dtype=bool)
    me = matriks_keranjang(test).reindex(columns=produk, fill_value=0)
    e = me.to_numpy(dtype=bool)
    n, n_te = len(a), len(e)
    min_hit = MIN_SUPPORT * n - 1e-9

    af = a.astype(np.float32)
    ko = np.rint(af.T @ af).astype(int)
    hitung = {(i,): int(ko[i, i]) for i in range(len(produk)) if ko[i, i] >= min_hit}
    satu = [i for (i,) in hitung]
    pasangan = [(i, j) for i, j in combinations(satu, 2) if ko[i, j] >= min_hit]
    hitung.update({p: int(ko[p]) for p in pasangan})
    set_pas = set(pasangan)
    tetangga: dict[int, list[int]] = {}
    for i, j in pasangan:
        tetangga.setdefault(i, []).append(j)
    for i, js in tetangga.items():
        for j, k in combinations(sorted(js), 2):
            if (j, k) in set_pas:
                c = _hitung(a, (i, j, k))
                if c >= min_hit:
                    hitung[(i, j, k)] = c

    nama = lambda idx: ", ".join(produk[i] for i in idx)
    itemsets, aturan, cache = [], [], {}

    def uji(idx):
        if idx not in cache:
            cache[idx] = _hitung(e, idx) / n_te if n_te else 0.0
        return cache[idx]

    for idx, c in hitung.items():
        conf_maks = 1.0
        if len(idx) > 1:
            conf_maks = 0.0
            for kanan in idx:
                kiri = tuple(i for i in idx if i != kanan)
                conf = c / hitung[kiri]
                conf_maks = max(conf_maks, conf)
                lift = conf / (hitung[(kanan,)] / n)
                if conf >= MIN_CONF and lift > MIN_LIFT:
                    s2, sk, sn = uji(idx), uji(kiri), uji((kanan,))
                    aturan.append({
                        "Aturan": f"{{{nama(kiri)}}} → {{{nama((kanan,))}}}",
                        "Jumlah_Item": len(idx),
                        "Anteseden": nama(kiri), "Konsekuen": produk[kanan],
                        "Train_Supp": c / n, "Train_Conf": conf, "Train_Lift": lift,
                        "Test_Supp": s2,
                        "Test_Conf": s2 / sk if sk else 0.0,
                        "Test_Lift": s2 / (sk * sn) if sk and sn else 0.0,
                    })
        itemsets.append({"Itemset": f"{{{nama(idx)}}}", "Jumlah Item": len(idx),
                         "Support": c / n, "Confidence": conf_maks, "Frekuensi": c})

    kolom = ["Aturan", "Jumlah_Item", "Anteseden", "Konsekuen", "Train_Supp", "Train_Conf",
             "Train_Lift", "Test_Supp", "Test_Conf", "Test_Lift"]
    r = pd.DataFrame(aturan, columns=kolom)
    r["Diff_Rel"] = (r["Train_Lift"] - r["Test_Lift"]).abs() / r["Train_Lift"]
    r["Stabil"] = (r["Test_Lift"] > MIN_LIFT) & (r["Diff_Rel"] <= TAU)
    return {"itemsets": pd.DataFrame(itemsets), "aturan": r}


def _cocok_mode(jml: pd.Series, mode: str) -> pd.Series:
    return {"eq_2": jml == 2, "eq_3": jml == 3, "le_3": jml <= 3}[mode]


def _redundan(r: pd.DataFrame) -> list[bool]:
    """Redundan bila ada aturan lebih umum (konsekuen sama) dengan confidence >=."""
    daftar = [(frozenset(a.split(", ")), k, c)
              for a, k, c in zip(r["Anteseden"], r["Konsekuen"], r["Train_Conf"])]
    return [any(k2 == k and a2 < a and c2 >= c for a2, k2, c2 in daftar) for a, k, c in daftar]


def saring_arm(arm: dict, mode: str) -> dict:
    its = arm["itemsets"]
    its = its[_cocok_mode(its["Jumlah Item"], mode)].sort_values(
        ["Support", "Itemset"], ascending=[False, True]).reset_index(drop=True)
    r = arm["aturan"]
    r = r[_cocok_mode(r["Jumlah_Item"], mode)].sort_values(
        ["Train_Lift", "Train_Conf"], ascending=False).reset_index(drop=True)
    st = r[r["Stabil"]].reset_index(drop=True)
    if len(st):
        st = st[~np.array(_redundan(st))].sort_values(
            ["Test_Lift", "Train_Lift"], ascending=False).reset_index(drop=True)
    for d in (its, r, st):
        d.insert(0, "No", range(1, len(d) + 1))
    cukup = len(r) > 1
    return {
        "itemsets": its, "awal": r, "stabil": st,
        "r_lift": r["Train_Lift"].corr(r["Test_Lift"]) if cukup else np.nan,
        "rho_lift": r["Train_Lift"].rank().corr(r["Test_Lift"].rank()) if cukup else np.nan,
        "r_conf": r["Train_Conf"].corr(r["Test_Conf"]) if cukup else np.nan,
        "mae_conf": (r["Train_Conf"] - r["Test_Conf"]).abs().mean() if len(r) else np.nan,
    }


# --------------------------------------------------------- REKOMENDASI HIBRIDA
def sample_r(n: int, k: int, seed: int) -> np.ndarray:
    """Tiru set.seed(seed); sample(n, k) milik R (>= 3.6), hasil berbasis 0.

    Dipakai agar 500 sesi evaluasi sama persis dengan versi R Shiny.
    """
    s = seed & 0xFFFFFFFF
    for _ in range(50):
        s = (69069 * s + 1) & 0xFFFFFFFF
    awal = []
    for _ in range(625):
        s = (69069 * s + 1) & 0xFFFFFFFF
        awal.append(s)
    rng = np.random.RandomState()
    rng.set_state(("MT19937", np.array(awal[1:], dtype=np.uint32), 624))
    acak = lambda: int(rng.randint(0, 2**32, dtype=np.uint32)) * 2.3283064365386963e-10

    def indeks(batas):
        if batas <= 1:
            return 0
        bit = math.ceil(math.log2(batas))
        while True:
            v = 0
            for _ in range(0, bit + 1, 16):
                v = 65536 * v + int(acak() * 65536)
            v &= (1 << bit) - 1
            if v < batas:
                return v

    x, hasil = list(range(n)), []
    for _ in range(k):
        j = indeks(n)
        hasil.append(x[j])
        n -= 1
        x[j] = x[n]
    return np.array(hasil)


def skor_dasar(train: pd.DataFrame, aturan: pd.DataFrame, n_sesi_train: int) -> pd.DataFrame:
    """Skor per produk: p_ml = 0,75 x popularitas + 0,25 x sinyal ARM (rumus versi Shiny)."""
    hit = train.groupby("itemDescription").size().rename("n").reset_index()
    hit = hit.sort_values(["n", "itemDescription"], ascending=[False, True]).reset_index(drop=True)
    ag = (aturan.assign(arm_skor=aturan["Train_Conf"] * aturan["Train_Lift"])
          .groupby("Konsekuen")
          .agg(arm_skor=("arm_skor", "max"), max_lift=("Train_Lift", "max"), max_conf=("Train_Conf", "max")))
    d = hit.merge(ag, how="left", left_on="itemDescription", right_index=True)
    d = d.fillna({"arm_skor": 0.0, "max_lift": 1.0, "max_conf": 0.0})
    d["p_arm"] = d["arm_skor"] / max(1e-6, d["arm_skor"].max())
    d["p_ml"] = (d["n"] / n_sesi_train * 0.75 + d["p_arm"] * 0.25).clip(0.01, 0.99)
    return d


def evaluasi_hibrida(dasar: pd.DataFrame, test: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ids = id_sesi(test)
    unik = ids.drop_duplicates().to_numpy()
    n = min(500, len(unik))
    pilih = unik[sample_r(len(unik), n, 42)]
    produk = dasar["itemDescription"].tolist()
    akt = (matriks_keranjang(test[ids.isin(pilih)])
           .reindex(columns=produk, fill_value=0).to_numpy(dtype=float))
    total = akt.sum(axis=1)
    p_ml, p_arm = dasar["p_ml"].to_numpy(), dasar["p_arm"].to_numpy()

    baris = []
    for k in (1, 3, 5, 10):
        diskon = 1 / np.log2(np.arange(1, k + 1) + 1)
        idcg = np.array([diskon[: int(min(t, k))].sum() for t in total])
        for alpha in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
            skor = np.round((1 - alpha) * p_ml + alpha * p_arm, 12)
            urut = np.lexsort((-p_ml, -skor))[:k]
            kena = akt[:, urut]
            hits = kena.sum(axis=1)
            baris.append({
                "Alpha": alpha, "K": k, "HR": (hits > 0).mean(), "Prec": (hits / k).mean(),
                "Rec": np.divide(hits, total, out=np.zeros(n), where=total > 0).mean(),
                "NDCG": np.divide(kena @ diskon, idcg, out=np.zeros(n), where=idcg > 0).mean(),
            })
    sens = pd.DataFrame(baris)

    tabel = []
    for k, g in sens.groupby("K"):
        hib = g[g["Alpha"] < 1].sort_values(["NDCG", "HR", "Alpha"], ascending=[False, False, True]).iloc[0]
        arm = g[g["Alpha"] == 1].iloc[0]
        for b, nama, status in ((hib, "Hybrid / ML Dominan", "Terbaik ⭐"), (arm, "ARM Murni (Lift)", "Rendah")):
            tabel.append({
                "No": len(tabel) + 1, "K (Top-K)": f"Top-{k}",
                "Bobot Alpha (α)": f"α = {b['Alpha']:.1f}".replace(".", ","), "Konfigurasi": nama,
                "Hit Rate (HR@K)": b["HR"], "Precision (Prec@K)": b["Prec"],
                "Recall (Rec@K)": b["Rec"], "NDCG@K": b["NDCG"], "Status": status,
            })
    return pd.DataFrame(tabel), sens


def simulasi_keranjang(dasar: pd.DataFrame, aturan: pd.DataFrame, keranjang: list[str]) -> pd.DataFrame:
    isi = set(keranjang)
    d = dasar[~dasar["itemDescription"].isin(isi)].copy()
    cocok = aturan[[bool(isi & set(a.split(", "))) for a in aturan["Anteseden"]]] if len(aturan) else aturan
    ag = cocok.groupby("Konsekuen").agg(aktif_rules=("Aturan", "size"), aktif_lift=("Train_Lift", "max"))
    d = d.merge(ag, how="left", left_on="itemDescription", right_index=True)
    d["aktif_rules"] = d["aktif_rules"].fillna(0).astype(int)
    dorongan = (d["aktif_rules"] * 0.03 + (d["aktif_lift"].fillna(d["max_lift"]) - 1).clip(lower=0) * 0.08).clip(upper=0.25)
    # Tanpa satu pun aturan yang cocok, skor dasar dipakai apa adanya (sama seperti versi Shiny)
    d["skor_ml"] = (d["p_ml"] + (dorongan if len(cocok) else 0)).clip(0.01, 0.99)
    d["aktif_lift"] = d["aktif_lift"].fillna(d["max_lift"])
    d = d.sort_values(["skor_ml", "aktif_lift"], ascending=False, kind="stable").reset_index(drop=True)
    d.insert(0, "Peringkat", range(1, len(d) + 1))
    return d
