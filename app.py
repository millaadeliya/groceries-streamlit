"""Dashboard Groceries Dataset - versi Streamlit dari aplikasi R Shiny."""
import html
import math
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

import analisis as an
import grafik as gr
import tema

JUDUL = "Dashboard Groceries Dataset"
st.set_page_config(page_title=JUDUL, page_icon="🛒", layout="wide", initial_sidebar_state="auto")

HALAMAN = [
    ("Overview", "home"),
    ("Preprocessing & Exploratory Data Analysis (EDA)", "table_chart"),
    ("Association Rule Mining (ARM)", "search"),
    ("Pemodelan Machine Learning", "bar_chart"),
    ("Hybrid Recommender", "show_chart"),
    ("Conclusion and Business Recommendations", "lightbulb"),
]
MODE_ARM = {"eq_2": "2 Item", "eq_3": "3 Item", "le_3": "≤ 3 Item"}

ss = st.session_state
ss.setdefault("hal", 0)
ss.setdefault("gelap", False)
ss.setdefault("mode_arm", "eq_2")
for _k in ("mode_arm", "sim_keranjang", "sim_top_k"):  # jaga pilihan saat berpindah halaman
    if _k in ss:
        ss[_k] = ss[_k]

P = tema.GELAP if ss.gelap else tema.TERANG
angka = gr.angka


# ============================================================ DATA (CACHE)
@st.cache_data(ttl=3600, show_spinner="Memuat data dari Google Sheets...")
def muat_data():
    waktu = datetime.now(ZoneInfo("Asia/Jakarta"))
    try:
        return an.baca_csv(an.URL_CSV), "Google Sheets", waktu, None
    except Exception as e:  # sheet privat, jaringan putus, atau kolom berubah
        return an.baca_csv(an.CSV_CADANGAN), "Salinan lokal", waktu, f"{type(e).__name__}: {e}"


# `versi` (waktu muat) menjadi kunci cache; argumen berawalan _ tidak di-hash.
@st.cache_resource(max_entries=2, show_spinner="Menyiapkan data...")
def paket_data(versi, _df):
    return an.siapkan_paket(_df)


@st.cache_resource(max_entries=2, show_spinner="Menghitung aturan asosiasi...")
def arm_dasar(versi, _paket):
    return an.hitung_arm(_paket["train"], _paket["test"])


@st.cache_resource(max_entries=6, show_spinner=False)
def arm_mode(versi, mode, _arm):
    return an.saring_arm(_arm, mode)


@st.cache_resource(max_entries=6, show_spinner="Mengevaluasi rekomendasi hibrida...")
def hibrida(versi, mode, _paket, _aturan):
    dasar = an.skor_dasar(_paket["train"], _aturan, _paket["n_train"])
    return dasar, *an.evaluasi_hibrida(dasar, _paket["test"])


@st.cache_resource(max_entries=2, show_spinner="Menyusun matriks keranjang...")
def matriks_train(versi, _train):
    return an.matriks_keranjang(_train).reset_index()


# ============================================================ HASIL EKSPERIMEN
# Angka tetap dari eksperimen pemodelan (sama seperti di server.R), bukan dihitung oleh aplikasi.
ML = pd.DataFrame({
    "Model": ["XGB Hybrid (RFM+ARM)", "RF Hybrid (RFM+ARM)", "XGB Baseline (RFM)", "RF Baseline (RFM)"],
    "Fitur": ["RFM + ARM", "RFM + ARM", "Hanya RFM", "Hanya RFM"],
    "Mean ROC-AUC": [0.5674, 0.5685, 0.5040, 0.5068],
    "Mean PR-AUC": [0.2461, 0.2414, 0.1111, 0.1093],
    "F1-Micro": [0.2348, 0.2253, 0.0073, 0.1118],
    "F1-Macro": [0.1960, 0.2023, 0.0061, 0.1027],
    "Hamming Loss": [0.0945, 0.1495, 0.1087, 0.1831],
    "Status": ["Terbaik ⭐", "Unggul", "Baseline", "Baseline"],
})
FITUR = pd.DataFrame({
    "Feature": ["active_rules_count_total", "max_rule_lift_any", "weighted_rule_conf_any",
                "frequency", "basket_size_history", "recency"],
    "Importance": [0.32, 0.28, 0.22, 0.11, 0.05, 0.02],
    "Tipe": ["Fitur ARM (Hybrid)"] * 3 + ["Fitur RFM (Tradisional)"] * 3,
})


# ============================================================ KOMPONEN UI
def tulis(isi):
    st.html(isi)


def ikon(nama, gaya=""):
    return f'<span class="ikon" style="{gaya}">{nama}</span>'


def judul(teks, sub=None):
    tulis(f'<div class="judul-hal">{teks}</div>' + (f'<div class="sub-hal">{sub}</div>' if sub else ""))


def kpi(*kartu):
    """kartu = (judul, nilai, ikon, subteks | None)"""
    isi = ""
    for i, (j, n, ik, s) in enumerate(kartu, 1):
        w = P["aksen"][i - 1]
        kecil = " kecil" if len(n) > 11 else ""
        isi += (f'<div class="kpi g{i}" style="border-top:4px solid {w}"><div class="kpi-j">{j}</div>'
                f'<div class="kpi-b"><div class="kpi-i" style="background:{w}">{ikon(ik)}</div>'
                f'<div class="kpi-n{kecil}">{n}</div></div>' + (f'<div class="kpi-s">{s}</div>' if s else "") + "</div>")
    tulis(f'<div class="kpi-grid">{isi}</div>')


def kotak(kunci, teks):
    c = st.container(border=True, key=f"box_{kunci}", height="stretch")
    c.html(f'<div class="box-h">{teks}</div>')
    return c


def grafik(fig, kunci, kaki=None):
    st.plotly_chart(fig, key=f"g_{kunci}", theme=None, width="stretch", config={"displayModeBar": False})
    if kaki:
        tulis(f'<div class="box-f">{kaki}</div>')


def ke_csv(df):
    return df.to_csv(index=False).encode("utf-8-sig")


def bar_unduh(info, df, nama, kunci, label="Download CSV", sub=None):
    a, b = st.columns([3, 1], vertical_alignment="center")
    a.html(f'<div class="info-tabel">{info}' + (f"<small>{sub}</small>" if sub else "") + "</div>")
    b.download_button(label, data=lambda: ke_csv(df), file_name=f"{nama}_{datetime.now():%Y%m%d}.csv",
                      mime="text/csv", icon=":material/download:", key=f"dl_{kunci}", on_click="ignore", width="stretch")


def tabel_html(df, digit=None):
    """Tabel HTML mengikuti tema. digit = {kolom: jumlah desimal}."""
    digit = digit or {}
    num = {c: pd.api.types.is_numeric_dtype(df[c]) for c in df.columns}
    warna = {"Terbaik ⭐": P["penting"], "Unggul": P["status_ok"], "Stabil": P["status_ok"], "Tervalidasi": P["status_ok"],
             "Rendah": P["bahaya"], "Tidak Stabil": P["bahaya"], "Tinggi": P["peringatan"]}
    kls = lambda c: ' class="angka"' if num[c] else ' class="aturan"' if c in ("Aturan", "Itemset") else ""
    kepala = "".join(f"<th{kls(c)}>{html.escape(str(c))}</th>" for c in df.columns)
    badan = []
    for r in df.itertuples(index=False):
        sel = ""
        for c, v in zip(df.columns, r):
            if isinstance(v, pd.Timestamp):
                t = f"{v:%Y-%m-%d}"
            elif num[c]:
                t = str(v) if c == "Member_number" else angka(v, digit.get(c, 0))
            else:
                t = "" if pd.isna(v) else html.escape(str(v))
            gaya = f' style="color:{warna[v]};font-weight:700"' if c in ("Status", "Prioritas") and v in warna else ""
            sel += f"<td{kls(c)}{gaya}>{t}</td>"
        badan.append(f"<tr>{sel}</tr>")
    tulis(f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{kepala}</tr></thead><tbody>{"".join(badan)}</tbody></table></div>')


@st.fragment
def tabel(df, kunci, digit=None, cari=None):
    """Tabel dengan pencarian, pengurutan, dan halaman (pengganti DT). cari = kolom yang dicari."""
    total = len(df)
    a, b, c, d = st.columns([1, 2, 1.6, 1.2])
    per = a.selectbox("Tampilkan", [10, 25, 50, 100], key=f"n_{kunci}")
    q = b.text_input("Cari", key=f"q_{kunci}", placeholder="Ketik lalu tekan Enter").strip()
    urut = c.selectbox("Urutkan", ["Bawaan", *df.columns], key=f"u_{kunci}")
    arah = d.selectbox("Arah", ["Naik", "Turun"], key=f"a_{kunci}", disabled=urut == "Bawaan")
    if q:
        cocok = pd.Series(False, index=df.index)
        for k in cari or df.columns:
            s = df[k].dt.strftime("%Y-%m-%d") if pd.api.types.is_datetime64_any_dtype(df[k]) else df[k].astype(str)
            cocok |= s.str.contains(q, case=False, regex=False)
        df = df[cocok]
    if urut != "Bawaan":
        df = df.sort_values(urut, ascending=arah == "Naik", kind="stable")
    n_hal = max(1, math.ceil(len(df) / per))
    kh = f"h_{kunci}"
    ss[kh] = min(max(1, ss.get(kh, 1)), n_hal)
    mulai = (ss[kh] - 1) * per
    tabel_html(df.iloc[mulai:mulai + per], digit)
    a, b = st.columns([3, 1.2])
    teks = f"Menampilkan {angka(mulai + 1 if len(df) else 0)} sampai {angka(min(mulai + per, len(df)))} dari {angka(len(df))} data"
    if q:
        teks += f" (disaring dari {angka(total)} total data)"
    a.html(f'<div class="tbl-info">{teks}</div>')
    b.number_input(f"Halaman (dari {angka(n_hal)})", 1, n_hal, step=1, key=kh)


def kartu_langkah(no, teks, sub):
    w = ["#1b365d", "#b26a00", "#008080", "#6d28d9", "#b91c1c"][no - 1]
    return f'<div class="kartu s{no}"><span class="no" style="background:{w}">{no}</span><div><b>{teks}</b>{sub}</div></div>'


def kartu_rekom(latar, ik, warna, teks, isi):
    return f'<div class="kartu s{latar}"><span class="bd" style="background:{warna}">{ikon(ik)}</span><div><b>{teks}</b>{isi}</div></div>'


# ============================================================ HALAMAN
def hal_overview():
    df = PAKET["mentah"]
    kpi(("Total Item Terjual", angka(len(df)), "shopping_cart", None),
        ("Total Pelanggan", angka(df["Member_number"].nunique()), "group", None),
        ("Total Transaksi", angka(len(df[["Member_number", "Date"]].dropna().drop_duplicates())), "receipt_long", None),
        ("Total Produk", angka(df["itemDescription"].nunique()), "inventory_2", None))
    with kotak("mentah", "Data Mentah (Sheet: mentah)"):
        bar_unduh("Seluruh baris data mentah", df, "data_mentah", "mentah")
        tabel(df, "mentah")


def hal_eda():
    judul("Preprocessing & Exploratory Data Analysis (EDA)")
    k = PAKET
    pct = k["n_kosong"] / max(1, len(k["mentah"]) * 3) * 100
    kpi(("Missing Values (NA)", f"{angka(k['n_kosong'])} ({angka(pct, 1)}%)", "check_circle", None),
        ("Duplikasi Dihapus", f"{angka(k['n_duplikat'])} Baris", "delete", None),
        ("Keranjang Belanja Unik", f"{angka(k['n_sesi'])} Sesi", "shopping_basket", None),
        ("Temporal Split (Train:Test)", f"{angka(k['n_train'])} : {angka(k['n_test'])}", "history", None))
    langkah = [("filter_alt", "1. Clean & Lowercase", "Trim spasi & lowercase 'itemDescription'"),
               ("calendar_today", "2. Parse Date", "Format Date ke YYYY-MM-DD"),
               ("content_copy", "3. Deduplikasi", f"-{angka(k['n_duplikat'])} baris kembar dalam 1 sesi"),
               ("shopping_bag", "4. Keranjang", f"Group Member + Date = {angka(k['n_sesi'])} sesi"),
               ("content_cut", "5. Temporal Split", f"Cut-off {k['cutoff']:%Y-%m-%d} (80% Train, 20% Test)")]
    with kotak("alur", "Alur Preprocessing Data & Data Split (Temporal 80:20)"):
        tulis('<div class="alur">' + "".join(
            f'<div class="s{i}">{ikon(ik)}<b>{t}</b><span class="k">{s}</span></div>'
            for i, (ik, t, s) in enumerate(langkah, 1)) + "</div>")
    a, b = st.columns(2)
    with a, kotak("top15", "Top 15 Produk Paling Sering Dibeli"):
        grafik(gr.top15(k["bersih"]), "top15")
    with b, kotak("ukuran", "Distribusi Ukuran Keranjang (Items per Transaction)"):
        grafik(gr.ukuran_keranjang(k["bersih"]), "ukuran")
    a, b = st.columns([7, 5])
    with a, kotak("tren", "Tren Transaksi Bulanan & Cut-off Split (2014-2015)"):
        grafik(gr.tren_bulanan(k["bersih"], k["cutoff"]), "tren")
    with b, kotak("hari", "Frekuensi Transaksi Berdasarkan Hari dalam Seminggu"):
        grafik(gr.per_hari(k["bersih"]), "hari")
    with kotak("banding", "Perbandingan Data Bersih Sebelum Split & Data Train (Lengkap)"):
        t1, t2 = st.tabs(["Data Bersih Sebelum Split", "Data Train"])
        with t1:
            bar_unduh("Menampilkan seluruh baris data bersih sebelum temporal split", k["bersih"], "data_bersih_sebelum_split", "bersih")
            tabel(k["bersih"], "bersih")
        with t2:
            bar_unduh("Menampilkan seluruh baris data train hasil temporal split", k["train"], "data_train", "train")
            tabel(k["train"], "train")


def tampil_aturan(r):
    d = r.drop(columns=["Stabil", "Diff_Rel"]).copy()
    d["Δ Lift (%)"] = r["Diff_Rel"] * 100
    d["Status"] = r["Stabil"].map({True: "Stabil", False: "Tidak Stabil"})
    d = d.rename(columns={"Jumlah_Item": "Jumlah Item", "Train_Supp": "Train Support", "Train_Conf": "Train Confidence",
                          "Train_Lift": "Train Lift", "Test_Supp": "Test Support", "Test_Conf": "Test Confidence", "Test_Lift": "Test Lift"})
    return d


DIGIT_ARM = {"Train Support": 4, "Train Confidence": 4, "Train Lift": 2, "Test Support": 4, "Test Confidence": 4,
             "Test Lift": 2, "Δ Lift (%)": 1}


def hal_arm():
    a, b = st.columns([3, 1], vertical_alignment="bottom")
    with a:
        judul("Ekstraksi & Validasi Aturan Asosiasi (ARM - Association Rule Mining)")
    b.selectbox("Filter Jumlah Item (Itemset Length)", list(MODE_ARM), format_func=MODE_ARM.get, key="mode_arm")
    m = ambil_arm()
    kpi(("Frequent Itemsets (Train)", f"{angka(len(m['itemsets']))} Itemsets", "account_tree", "Apriori (Supp ≥ 0,001 | Filter Item Aktif)"),
        ("Aturan Awal (Latih)", f"{angka(len(m['awal']))} Aturan", "description", "Conf ≥ 0,10 | Train_Lift > 1,0"),
        ("Aturan Stabil (Tervalidasi)", f"{angka(len(m['stabil']))} Aturan", "verified_user", "Δ Lift ≤ 25% (TAU = 0,25) | Test_Lift > 1,0"),
        ("Korelasi Global (Train vs Test)", f"r = {angka(m['r_lift'], 4)}", "show_chart",
         f"Spearman = {angka(m['rho_lift'], 4)} | MAE Conf = {angka(m['mae_conf'], 4)}"))
    a, b = st.columns([7, 5])
    with a, kotak("sebar", "Validasi Stabilitas: Scatter Plot Lift (Train vs Test)"):
        if len(m["awal"]):
            grafik(gr.sebar_lift(m["awal"]), "sebar",
                   "Titik mendekati garis diagonal (y = x) menandakan konsistensi aturan lintas periode. Arahkan kursor ke titik untuk melihat aturannya.")
        else:
            st.info("Tidak ada aturan untuk filter ini.")
    with b, kotak("tahap", "Tahapan Ekstraksi, Validasi & Pruning ARM"):
        tulis('<div class="tumpuk">'
              + kartu_langkah(1, "Frequent Itemsets (Apriori)", "Dihitung langsung dari Data Train (supp ≥ 0,001)")
              + kartu_langkah(2, "Aturan Awal Data Train", "Difilter berdasarkan conf ≥ 0,10, lift > 1,0 & jumlah item")
              + kartu_langkah(3, "Kalkulasi Ulang pada Data Test", "Hitung Support, Confidence, Lift Uji secara Independen")
              + kartu_langkah(4, "Pruning Stabilitas & Redundansi", "Δ Lift ≤ 25% (TAU = 0,25) & Penghapusan Aturan Redundan")
              + kartu_langkah(5, "Hasil Aturan Stabil", "Aturan tervalidasi lintas waktu & siap dipakai") + "</div>")
    with kotak("tabel_arm", "Tabel Hasil Association Rule Mining"):
        t1, t2, t3, t4 = st.tabs(["Aturan Asosiasi Stabil (Tervalidasi)", "Aturan Awal (Latih)",
                                  "Frequent Itemsets (Train)", "Matriks Keranjang (Sesi × Produk)"])
        with t1:
            bar_unduh("Aturan tervalidasi yang memenuhi kriteria stabilitas temporal (Δ Lift ≤ 25%)", m["stabil"],
                      "aturan_arm_stabil", "stabil", "Download Aturan Stabil")
            tabel(tampil_aturan(m["stabil"]), "stabil", DIGIT_ARM)
        with t2:
            bar_unduh("Seluruh kandidat aturan dari Data Train (Conf ≥ 0,10 & Train Lift > 1,0) beserta metrik Data Test",
                      m["awal"], "aturan_awal_latih", "awal", "Download Aturan Awal")
            tabel(tampil_aturan(m["awal"]), "awal", DIGIT_ARM)
        with t3:
            bar_unduh("Kombinasi produk yang sering muncul bersamaan di Data Train (Support ≥ 0,001)", m["itemsets"],
                      "frequent_itemsets_train", "itemsets", "Download Itemsets")
            tabel(m["itemsets"], "itemsets", {"Support": 4, "Confidence": 4})
        with t4:
            mat = matriks_train(VERSI, PAKET["train"])
            bar_unduh("Matriks biner (0/1) keranjang belanja data latih", mat, "matriks_keranjang_train", "matriks",
                      "Download Matriks", "Pencarian berlaku pada Sesi_ID (nomor member_tanggal). Geser ke samping untuk produk lain.")
            tabel(mat, "matriks", cari=["Sesi_ID"])


def hal_ml():
    judul("Pemodelan Machine Learning: Multi-Label Classification",
          "Prediksi Pembelian Bersamaan Top-10 Produk Populer Menggunakan Hybrid Features (RFM + Association Rules)")
    kpi(("Model Terbaik (Best Score)", "XGBoost Hybrid", "psychology", "MultiOutputClassifier (n=200)"),
        ("Mean PR-AUC Teratas", "0,2461", "star", "+121,5% vs Baseline (0,1111)"),
        ("Hamming Loss Terendah", "0,0945", "verified_user", "Tingkat kesalahan label terendah (XGB Hybrid)"),
        ("F1-Score Micro / Macro", "0,2348 / 0,1960", "bar_chart", "RF Hybrid: 0,2253 / 0,2023"))
    a, b = st.columns([7, 5])
    with a, kotak("model", "Komparasi Metrik Evaluasi Model (Baseline vs Hybrid)"):
        grafik(gr.komparasi_model(ML), "model",
               "Baseline (Hanya RFM) vs Hybrid (RFM + Aturan Asosiasi / ARM). Penambahan fitur ARM meningkatkan PR-AUC >100%. Hamming Loss: makin rendah makin baik.")
    with b, kotak("fitur", "Kepentingan Fitur (Feature Importance) - XGB Hybrid"):
        grafik(gr.kepentingan_fitur(FITUR), "fitur",
               "Fitur relasional ARM (Rules Count, Lift, Confidence) mendominasi kontribusi keputusan model (>80%).")
    with kotak("tabel_ml", "Tabel Performa Komparasi Model Klasifikasi Multi-Label (Test Set)"):
        bar_unduh("Evaluasi Multi-Label pada Top-10 Produk Populer", ML, "ml_multi_label_evaluation", "ml", "Download Laporan Evaluasi",
                  "Target (Top-10 Y): whole milk, other vegetables, rolls/buns, soda, yogurt, root vegetables, tropical fruit, bottled water, sausage, citrus fruit.")
        tabel_html(ML, {c: 4 for c in ML.columns[2:7]})
        tulis("""<div class="catatan s1"><b>Analisis & Kesimpulan Model Terbaik:</b><ul>
<li><b>Dampak Signifikan Fitur ARM:</b> Penambahan fitur asosiasi (active_rules_count_total, max_rule_lift_any, weighted_rule_conf_any) menaikkan Mean PR-AUC dari ~0,11 menjadi ~0,24 (lonjakan >100%) dan melipatgandakan F1-Score.</li>
<li><b>Model Pemenang (Champion Model):</b> XGBoost Hybrid (RFM+ARM) meraih PR-AUC tertinggi (0,2461), F1-Micro terbaik (0,2348), serta Hamming Loss paling rendah (0,0945).</li>
<li><b>Rekomendasi Implementasi:</b> Model hybrid ini dapat digunakan sebagai mesin dasar (backend) dalam generator rekomendasi cross-selling dinamis secara real-time.</li></ul></div>""")


def hal_hibrida():
    m = ambil_arm()
    aturan = m["awal"]
    dasar, ev, sens = hibrida(VERSI, ss.mode_arm, PAKET, aturan)
    judul("Sistem Rekomendasi Hibrida (ARM + ML) & Simulasi Keranjang Belanja",
          "Komponen Terbaik Tervalidasi (Alpha Default α = 0,0) & Simulasi Keranjang Belanja Real-Time")
    kpi(("Konfigurasi Terbaik", "XGB Hybrid (α = 0,0)", "psychology", "NDCG@5 = 0,1714 (ML Dominan)"),
        ("Hit Rate Teratas (HR@10)", "41,4%", "target", "+18,3% vs ARM Murni (35,0%)"),
        ("Akurasi Rekomendasi Utama (HR@1)", "8,8%", "star", "vs ARM Murni: 4,2% (+109% lift)"),
        ("Ground Truth Test Sample", "500 Transaksi (Masking)", "check_box", "Randomly Hidden Target Product"))
    a, b = st.columns(2)
    with a, kotak("topk", "Metrik Evaluasi Rekomendasi Top-K: Hybrid vs ARM Murni (α = 1,0)"):
        grafik(gr.komparasi_topk(ev), "topk", "Hybrid memakai α terbaik (α < 1,0) pada setiap K; ARM Murni memakai α = 1,0.")
    with b, kotak("alpha", "Analisis Dampak Bobot Alpha (α) terhadap NDCG@K"):
        b5 = sens[(sens["K"] == 5) & (sens["Alpha"] < 1)].sort_values("NDCG").iloc[-1]
        b10 = sens[(sens["K"] == 10) & (sens["Alpha"] < 1)].sort_values("NDCG").iloc[-1]
        grafik(gr.dampak_alpha(sens), "alpha",
               f"Terbaik: NDCG@10 = {angka(b10['NDCG'], 4)} (α = {angka(b10['Alpha'], 1)}) dan NDCG@5 = {angka(b5['NDCG'], 4)} (α = {angka(b5['Alpha'], 1)}).")
    with kotak("tabel_hib", "Tabel Detail Performa Rekomendasi Hibrida Lintas Parameter Alpha (α) & Top-K"):
        bar_unduh("Rekapitulasi HR@K, Precision@K, Recall@K & NDCG@K", ev, "hybrid_recommender_evaluation", "hib", "Download Laporan Evaluasi",
                  f"Dihitung aplikasi dari 500 sesi data uji dengan aturan {MODE_ARM[ss.mode_arm]} (mengikuti filter di halaman ARM).")
        tabel_html(ev, {c: 4 for c in ev.columns[4:8]})
        tulis("""<div class="catatan s1"><b>Temuan & Implikasi Sistem Rekomendasi Hibrida:</b><ul>
<li><b>Dominasi Model ML:</b> Model XGBoost Hybrid (α = 0,0 s/d 0,2) secara konsisten memberikan performa terbaik. Alpha terbaik = 0,0 berdasarkan NDCG@5 (0,1714) dan HR@10 (41,4%).</li>
<li><b>Peran Sinergis ARM:</b> Meskipun performa terbaik didapat saat Alpha mendekati 0, fitur ARM (Rules Count, Max Lift, Weighted Confidence) berkontribusi sangat besar di dalam model ML itu sendiri sebagai fitur hibrida.</li>
<li><b>Kelemahan ARM Murni (α = 1,0):</b> Rekomendasi yang hanya berdasarkan aturan asosiasi statis menurunkan performa (HR@1 turun dari 8,8% ke 4,2%) karena tidak mempertimbangkan riwayat belanja personal (recency, frequency) yang dimiliki model ML.</li></ul></div>""")

    judul("Simulasi Keranjang Belanja Real-Time (α = 0,0)",
          "Coba rekomendasi produk secara langsung dengan memilih item keranjang aktif dan jumlah Top-K.")
    simulasi(dasar, aturan)


@st.fragment
def simulasi(dasar, aturan):
    produk = dasar["itemDescription"].tolist()
    if "sim_keranjang" not in ss:
        ss.sim_keranjang = [p for p in ("yogurt", "rolls/buns") if p in produk] or produk[:2]
    ss.sim_keranjang = [p for p in ss.sim_keranjang if p in produk]
    ss.setdefault("sim_top_k", "Top-5")
    a, b = st.columns([5, 7])
    with a, kotak("sim_in", "Input Simulasi Keranjang"):
        isi = st.multiselect("Item dalam Keranjang Aktif", produk, key="sim_keranjang",
                             placeholder="Ketik atau pilih produk dalam keranjang...")
        top = st.selectbox("Jumlah Rekomendasi (Top-K)", ["Top-3", "Top-5", "Top-10", "Semua Produk"], key="sim_top_k")
        d = an.simulasi_keranjang(dasar, aturan, isi)
        n = len(d) if top == "Semua Produk" else int(top.split("-")[1])
        maks = angka(d["skor_ml"].max(), 4) if len(d) else "0,0000"
        tulis(f"""<div class="catatan s1"><b>Ringkasan Keranjang & Sinyal Rekomendasi Aktif</b><br>
Mode bobot terbaik: α = 0,0 (SkorAkhir = SkorML)<div class="konteks" style="margin-top:12px">
<div class="s2">Item Keranjang<b>{len(isi)}</b></div><div class="s3">Kandidat Produk<b>{angka(len(d))}</b></div>
<div class="s4">Skor ML Maks<b>{maks}</b></div></div></div>""")
    with b, kotak("sim_out", "Grafik Peringkat Kandidat Rekomendasi (Simulasi Keranjang)"):
        if len(d):
            grafik(gr.peringkat_simulasi(d.head(min(n, 15))), "sim",
                   "Produk yang sudah ada di keranjang aktif otomatis dikeluarkan dari daftar rekomendasi.")
        else:
            st.info("Semua produk sudah ada di keranjang.")
    with kotak("sim_tabel", "Tabel Daftar Rekomendasi Hasil Simulasi Keranjang"):
        t = pd.DataFrame({
            "Peringkat": d["Peringkat"], "Produk Kandidat": d["itemDescription"], "Skor ML (α = 0,0)": d["skor_ml"],
            "Skor ARM (Lift)": d["aktif_lift"], "Aturan Aktif": d["aktif_rules"],
            "Keterangan": (d["aktif_rules"] > 0).map({True: "Dipicu Item Keranjang", False: "Rekomendasi Umum ML"})}).head(n)
        dg = {"Skor ML (α = 0,0)": 4, "Skor ARM (Lift)": 4}
        bar_unduh("Peringkat Produk Direkomendasikan", d, "simulasi_rekomendasi_keranjang", "sim", "Download Hasil Simulasi",
                  "Dihitung menggunakan bobot terbaik α = 0,0.")
        if top == "Semua Produk":
            tabel(t, "sim", dg, cari=["Produk Kandidat"])
        else:
            tabel_html(t, dg)


def hal_kesimpulan():
    m = ambil_arm()
    judul("Kesimpulan Menyeluruh, Rekomendasi Bisnis & Insight Strategis",
          "Sintesis Temuan Eksperimen Pemodelan Machine Learning & Sistem Rekomendasi Hibrida (ARM + ML)")
    kpi(("Validasi Stabilitas ARM", "MAE = 4,63%", "check_circle", "Δ Lift ≤ 25% | Korelasi Conf: 0,6212"),
        ("Akurasi Puncak (HR@5)", "25,4%", "target", "1 dari 4 sesi mendapat rekomendasi tepat"),
        ("Kualitas Ranking (NDCG@5)", "0,1714", "star", "XGBoost Hybrid (α = 0,0) Paling Optimal"),
        ("Tingkat Error Terendah", "0,0945", "verified_user", "Hamming Loss < 10% (XGB Hybrid)"))
    a, b = st.columns([7, 5])
    with a, kotak("ringkas", "Ringkasan Hasil Eksperimen: Dampak Fitur ARM Terhadap Model"):
        grafik(gr.ringkas_model(ML), "ringkas", "Penambahan fitur ARM meningkatkan PR-AUC +121,5% dan menekan Hamming Loss hingga <0,095.")
    with b, kotak("top5", "Peta Hubungan Asosiasi Produk Utama (Top-5 Asosiasi Stabil)"):
        if len(m["stabil"]):
            grafik(gr.top5_stabil(m["stabil"]), "top5",
                   f"{min(5, len(m['stabil']))} aturan stabil teratas, filter {MODE_ARM[ss.mode_arm]} (diatur di halaman ARM).")
        else:
            st.info("Tidak ada aturan stabil untuk filter ini.")
    a, b = st.columns(2)
    with a, kotak("rekom_a", "A. Optimalisasi Tata Letak Toko (Product Placement) & Bundling"):
        tulis('<div class="tumpuk">'
              + kartu_rekom(1, "store", "#1b365d", "Cross-Merchandising Fisik di Lantai Toko", "Tempatkan produk konsekuen populer (whole milk & other vegetables) berdekatan dengan anteseden stabil (yogurt, rolls/buns, sausage, tropical fruit) pada rak atau lorong komplementer agar memicu pembelian impulsif.")
              + kartu_rekom(2, "sell", "#b26a00", "Paket Bundling Sarapan & Kebutuhan Harian", "Rancang promo bundle terarah (misalnya yogurt + whole milk atau rolls/buns + whole milk/other vegetables) untuk menaikkan ukuran keranjang rata-rata dan konversi transaksi.")
              + kartu_rekom(3, "inventory_2", "#008080", "Manajemen Stok & Penjadwalan Replenishment", "Sinkronkan ketersediaan stok item pemicu dan item target terutama pada hari puncak transaksi serta periode mendekati akhir siklus belanja.") + "</div>")
    with b, kotak("rekom_b", "B. Implementasi Sistem Rekomendasi Digital & Operasional ML"):
        tulis('<div class="tumpuk">'
              + kartu_rekom(4, "smart_toy", "#6d28d9", "Deploy XGBoost Hybrid sebagai Mesin Rekomendasi Utama", "Gunakan XGBoost Hybrid (dengan bobot ranking α = 0,0 s/d 0,2) untuk menghasilkan rekomendasi Top-5 hingga Top-10 secara personal berdasarkan riwayat RFM dan sinyal asosiasi ARM.")
              + kartu_rekom(1, "shopping_cart", "#008080", "Cross-Selling Real-Time di Keranjang / Checkout", "Tampilkan saran add-on produk secara dinamis saat pelanggan menambah item ke keranjang belanja atau menjelang pembayaran dengan memanfaatkan akurasi HR@10 sebesar 41,4%.")
              + kartu_rekom(5, "sync", "#b91c1c", "Retraining Berkala & Pemantauan Drift Temporal", "Evaluasi stabilitas aturan asosiasi (Δ Lift) dan metrik PR-AUC/NDCG secara periodik untuk menangkap pergeseran pola musiman dan perilaku pelanggan baru.") + "</div>")
    k = PAKET
    ringkasan = pd.DataFrame([
        ("Preprocessing & Split", f"{angka(k['n_kosong'])} missing value, {angka(k['n_duplikat'])} duplikasi dihapus, {angka(k['n_sesi'])} keranjang unik (Train {angka(k['n_train'])} : Test {angka(k['n_test'])})", "Selesai"),
        ("Association Rule Mining", "Diperoleh langsung dari Data Train & divalidasi pada Data Test (Δ Lift ≤ 25%)", "Tervalidasi"),
        ("Multi-Label Classification", "XGBoost Hybrid unggul dengan Mean PR-AUC 0,2461 (+121,5% vs Baseline) & Hamming Loss 0,0945", "Terbaik ⭐"),
        ("Hybrid Recommender System", "Konfigurasi terbaik XGBoost Hybrid (α = 0,0): HR@1 = 8,8%, HR@5 = 25,4%, HR@10 = 41,4%, NDCG@5 = 0,1714", "Terbaik ⭐"),
        ("Rekomendasi Tata Letak & Promo", "Cross-merchandising & bundling produk pemicu (yogurt, rolls/buns, sausage) dengan whole milk & sayuran", "Tinggi"),
        ("Rekomendasi Sistem Digital", "Deploy XGBoost Hybrid untuk cross-selling real-time di keranjang/checkout & retraining berkala", "Tinggi"),
    ], columns=["Aspek", "Temuan / Metrik Utama", "Prioritas"])
    with kotak("eksekutif", "Ringkasan Eksekutif Hasil Analisis & Aksi Strategis"):
        bar_unduh("Rekapitulasi Temuan & Rekomendasi Utama", ringkasan, "kesimpulan_rekomendasi_bisnis", "simpul", "Download Ringkasan")
        tabel_html(ringkasan)


def ambil_arm():
    return arm_mode(VERSI, ss.mode_arm, arm_dasar(VERSI, PAKET))


# ============================================================ RANGKA APLIKASI
tulis(tema.css(P))


def ganti_tema():
    ss.gelap = not ss.gelap


def pindah(i):
    ss.hal = i


with st.sidebar:
    tulis('<div class="label-seksi">Menu Navigasi</div>')
    for i, (nama, ik) in enumerate(HALAMAN):
        with st.container(key=f"nav_{'aktif' if ss.hal == i else 'biasa'}_{i}"):
            st.button(nama, icon=f":material/{ik}:", key=f"tab_{i}", on_click=pindah, args=(i,), width="stretch")
    tulis('<div class="label-seksi" style="margin-top:14px">Kontrol Data</div>')
    if st.button("Muat Ulang Data", icon=":material/sync:", key="btn_refresh", width="stretch"):
        muat_data.clear()

with st.container(key="header"):
    a, b = st.columns([4, 1], vertical_alignment="center")
    a.html(f'<div class="judul-app">{ikon("shopping_cart")}{JUDUL}</div>')
    b.button("Mode Terang" if ss.gelap else "Mode Gelap", icon=":material/light_mode:" if ss.gelap else ":material/dark_mode:",
             key="toggle_tema", on_click=ganti_tema, width="stretch")

DF, SUMBER, WAKTU, GALAT = muat_data()
VERSI = WAKTU.isoformat()
PAKET = paket_data(VERSI, DF)
if ss.get("versi") != VERSI:
    ss.versi = VERSI
    st.toast(f"Data berhasil dimuat ({angka(len(DF))} baris).", icon=":material/check_circle:")
if GALAT:
    st.warning("Google Sheets tidak bisa dibaca, jadi dashboard memakai salinan data di folder `data/`. "
               f"Pastikan spreadsheet dibagikan ke siapa saja yang memiliki link, lalu klik Muat Ulang Data. ({GALAT})")
with st.sidebar:
    tulis(f'<div class="info-sumber">Sumber: {SUMBER}<br>Dimuat: {WAKTU:%d-%m-%Y %H:%M} WIB<br>{angka(len(DF))} baris</div>')

[hal_overview, hal_eda, hal_arm, hal_ml, hal_hibrida, hal_kesimpulan][ss.hal]()
