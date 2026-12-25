"""Grafik Plotly. Kanvas grafik selalu putih pada kedua mode, seperti versi Shiny."""
import pandas as pd
import plotly.graph_objects as go

TINTA, BIRU, TOSKA, EMAS, MERAH = "#102027", "#1b365d", "#008080", "#e69500", "#b91c1c"
SKALA = [[0, TOSKA], [1, BIRU]]


def angka(x, d=0):
    if x is None or pd.isna(x):
        return "-"
    return f"{x:,.{d}f}".translate(str.maketrans(",.", ".,"))


def _tata(fig, tinggi, x=None, y=None, legenda=False, **kw):
    fig.update_layout(
        height=tinggi, paper_bgcolor="#fff", plot_bgcolor="#fff", separators=",.",
        font=dict(family="Inter, sans-serif", size=12, color=TINTA),
        margin=dict(l=12, r=18, t=46 if legenda else 18, b=12), showlegend=legenda,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title=None),
        hoverlabel=dict(font_family="Inter, sans-serif"), bargap=0.3, **kw)
    sumbu = dict(gridcolor="#E2E8F0", zeroline=False, automargin=True, title_font=dict(size=12),
                 title_standoff=10, fixedrange=True)
    fig.update_xaxes(title_text=x, **sumbu)
    fig.update_yaxes(title_text=y, **sumbu)
    return fig


def _batang_h(label, nilai, teks, warna, ruang=1.25, **kw):
    fig = go.Figure(go.Bar(x=nilai, y=label, orientation="h", text=teks, textposition="outside",
                           cliponaxis=False, marker=warna, hovertemplate="%{y}: %{text}<extra></extra>", **kw))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(range=[0, max(nilai) * ruang], tickformat=",")
    return fig


def top15(b):
    s = b["itemDescription"].value_counts().head(15)
    teks = [f"{angka(v)} ({angka(v / len(b) * 100, 1)}%)" for v in s]
    fig = _batang_h(s.index.tolist(), s.tolist(), teks, dict(color=s.tolist(), colorscale=SKALA), 1.3)
    return _tata(fig, 430, "Frekuensi Pembelian")


def ukuran_keranjang(b):
    u = b.groupby(["Member_number", "Date"]).size()
    d = u.value_counts().sort_index()
    palet = [TINTA, BIRU, "#2c5282", "#006666", TOSKA, EMAS, "#d97706", MERAH]
    fig = go.Figure(go.Bar(
        x=d.index, y=d.values, marker_color=[palet[i % 8] for i in range(len(d))], cliponaxis=False,
        text=[f"{angka(v)}<br>({angka(v / d.sum() * 100, 1)}%)" for v in d.values], textposition="outside",
        hovertemplate="%{x} produk: %{y:,} sesi<extra></extra>"))
    fig.update_xaxes(dtick=1, showgrid=False)
    fig.update_yaxes(range=[0, d.max() * 1.15], tickformat=",d")
    fig.add_annotation(x=0.97, y=0.8, xref="paper", yref="paper", showarrow=False, align="left",
                       bgcolor="#f4f7f9", bordercolor="#a6bad1", borderpad=8,
                       text=f"<b>Rata-rata: {angka(u.mean(), 2)} item<br>Median: {angka(u.median())} item</b>")
    return _tata(fig, 430, "Jumlah Produk per Keranjang (Basket Size)", "Jumlah Transaksi (Sesi)")


def tren_bulanan(b, cutoff):
    s = b[["Member_number", "Date"]].drop_duplicates()
    d = s.groupby(s["Date"].dt.to_period("M").dt.to_timestamp()).size()
    fig = go.Figure(go.Scatter(
        x=d.index, y=d.values, mode="lines+markers", fill="tozeroy", fillcolor="rgba(0,128,128,.15)",
        line=dict(color=BIRU, width=2.5), marker=dict(color=EMAS, size=7),
        hovertemplate="%{x|%Y-%m}: %{y:,} transaksi<extra></extra>"))
    fig.add_shape(type="line", x0=cutoff, x1=cutoff, y0=0, y1=1, yref="paper", line=dict(color=MERAH, dash="dash", width=2))
    fig.add_annotation(x=cutoff, y=0.1, yref="paper", xanchor="right", xshift=-6, showarrow=False, align="right",
                       font_color=MERAH, text=f"<b>Cut-off Split: {cutoff:%Y-%m-%d}<br>(Train 80% : Test 20%)</b>")
    fig.update_xaxes(dtick="M2", tickformat="%Y-%m", tickangle=-45)
    fig.update_yaxes(rangemode="tozero")
    return _tata(fig, 370, "Bulan (2014 - 2015)", "Jumlah Transaksi Belanja")


def per_hari(b):
    hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    s = b[["Member_number", "Date"]].drop_duplicates()
    d = s["Date"].dt.dayofweek.value_counts().reindex(range(7), fill_value=0)
    fig = go.Figure(go.Bar(
        x=hari, y=d.values, marker_color=[TINTA, BIRU, "#2c5282", "#006666", TOSKA, EMAS, MERAH], cliponaxis=False,
        text=[f"{angka(v)}<br>({angka(v / d.sum() * 100, 1)}%)" for v in d.values], textposition="outside",
        hovertemplate="%{x}: %{y:,} transaksi<extra></extra>"))
    fig.update_yaxes(range=[0, d.max() * 1.2], tickformat=",d")
    fig.update_xaxes(showgrid=False)
    return _tata(fig, 370, "Hari", "Jumlah Transaksi Belanja")


def sebar_lift(r):
    fig = go.Figure()
    semua = pd.concat([r["Train_Lift"], r["Test_Lift"], pd.Series([1.0])])
    lo, hi = semua.min() - 0.08, semua.max() + 0.12
    fig.add_trace(go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines", line=dict(color="#4a6b82", dash="dash"),
                             name="y = x", hoverinfo="skip"))
    for ok, nama, warna, simbol in ((True, "Stabil (Tervalidasi)", TOSKA, "circle"), (False, "Tidak Stabil", MERAH, "diamond")):
        g = r[r["Stabil"] == ok]
        fig.add_trace(go.Scatter(
            x=g["Train_Lift"], y=g["Test_Lift"], mode="markers", name=nama, customdata=g[["Aturan"]],
            marker=dict(color=warna, size=11, symbol=simbol, line=dict(color="#fff", width=1)),
            hovertemplate="%{customdata[0]}<br>Train Lift %{x:.2f} | Test Lift %{y:.2f}<extra></extra>"))
    fig.update_xaxes(range=[lo, hi])
    fig.update_yaxes(range=[lo, hi])
    return _tata(fig, 470, "Train Lift", "Test Lift", legenda=True)


def _kelompok(df, x, y, grup, warna, tinggi, ylab, digit=4, persen=False, xlab=None):
    fig = go.Figure()
    for nama, w in warna.items():
        g = df[df[grup] == nama]
        teks = [angka(v * 100, 1) + "%" if persen else angka(v, digit) for v in g[y]]
        fig.add_trace(go.Bar(x=g[x], y=g[y], name=nama, marker_color=w, text=teks, textposition="outside",
                             textangle=0, cliponaxis=False, hovertemplate=f"{nama}<br>%{{x}}: %{{text}}<extra></extra>"))
    fig.update_layout(barmode="group")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(range=[0, df[y].max() * 1.15], tickformat=".0%" if persen else None)
    return _tata(fig, tinggi, xlab, ylab, legenda=True)


def komparasi_model(ml):
    urut = ["F1-Micro", "Hamming Loss", "Mean PR-AUC", "Mean ROC-AUC"]
    d = ml.melt(id_vars="Model", value_vars=urut, var_name="Metrik", value_name="Skor")
    fig = _kelompok(d, "Metrik", "Skor", "Model", {
        "XGB Baseline (RFM)": "#f59e0b", "RF Baseline (RFM)": "#b45309",
        "RF Hybrid (RFM+ARM)": TOSKA, "XGB Hybrid (RFM+ARM)": BIRU}, 430, "Nilai Metrik", digit=3)
    fig.update_layout(bargap=0.15)
    return fig


def kepentingan_fitur(f):
    warna = {"Fitur ARM (Hybrid)": BIRU, "Fitur RFM (Tradisional)": TOSKA}
    fig = go.Figure()
    for nama, w in warna.items():
        g = f[f["Tipe"] == nama]
        fig.add_trace(go.Bar(x=g["Importance"], y=g["Feature"], orientation="h", name=nama, marker_color=w,
                             text=[f"{v:.0%}" for v in g["Importance"]], textposition="outside", cliponaxis=False,
                             hovertemplate="%{y}: %{text}<extra></extra>"))
    fig.update_yaxes(categoryorder="array", categoryarray=f["Feature"].tolist()[::-1], showgrid=False)
    fig.update_xaxes(range=[0, 0.38], tickformat=".0%")
    return _tata(fig, 430, "Kontribusi Kepentingan (Relative Importance)", legenda=True)


def komparasi_topk(ev):
    return _kelompok(ev, "K (Top-K)", "Hit Rate (HR@K)", "Konfigurasi",
                     {"Hybrid / ML Dominan": BIRU, "ARM Murni (Lift)": EMAS}, 420, "Hit Rate (HR@K)",
                     persen=True, xlab="Tingkatan Rekomendasi (Top-K)")


def dampak_alpha(s):
    fig = go.Figure()
    for k, w in ((10, BIRU), (5, TOSKA), (3, MERAH), (1, EMAS)):
        g = s[s["K"] == k]
        fig.add_trace(go.Scatter(x=g["Alpha"], y=g["NDCG"], mode="lines+markers", name=f"Top-{k}",
                                 line=dict(color=w, width=2.5), marker_size=9,
                                 hovertemplate=f"Top-{k} | α = %{{x:.1f}}<br>NDCG %{{y:.4f}}<extra></extra>"))
    fig.update_xaxes(dtick=0.2, tickformat=".1f")
    fig.update_yaxes(range=[0, s["NDCG"].max() * 1.15])
    return _tata(fig, 420, "Bobot Alpha (α): 0,0 = ML Murni, 1,0 = ARM Murni", "NDCG@K", legenda=True)


def peringkat_simulasi(d):
    fig = go.Figure()
    for ada, nama, w in ((True, "Terkait Aturan Keranjang (ARM + ML)", BIRU), (False, "Prior & Profil ML", TOSKA)):
        g = d[(d["aktif_rules"] > 0) == ada]
        fig.add_trace(go.Bar(x=g["skor_ml"], y=g["itemDescription"], orientation="h", name=nama, marker_color=w,
                             text=[angka(v, 4) for v in g["skor_ml"]], textposition="outside", cliponaxis=False,
                             hovertemplate="%{y}: %{text}<extra></extra>"))
    fig.update_yaxes(categoryorder="array", categoryarray=d["itemDescription"].tolist()[::-1], showgrid=False)
    fig.update_xaxes(range=[0, d["skor_ml"].max() * 1.2])
    return _tata(fig, 470, "Skor Prediksi (α = 0,0)", legenda=True)


def ringkas_model(ml):
    peta = {"XGB Baseline (RFM)": "XGB Baseline (Hanya RFM)", "XGB Hybrid (RFM+ARM)": "XGB Hybrid (RFM + ARM)"}
    d = ml[ml["Model"].isin(peta)].assign(Varian=lambda x: x["Model"].map(peta))
    d = d.melt(id_vars="Varian", value_vars=["F1-Micro", "Hamming Loss", "Mean PR-AUC"], var_name="Metrik", value_name="Skor")
    return _kelompok(d, "Metrik", "Skor", "Varian",
                     {"XGB Baseline (Hanya RFM)": EMAS, "XGB Hybrid (RFM + ARM)": BIRU}, 380, "Nilai Metrik")


def top5_stabil(r):
    d = r.head(5)
    teks = [f"Lift: {angka(l, 2)} | Conf: {angka(c * 100, 1)}%" for l, c in zip(d["Train_Lift"], d["Train_Conf"])]
    label = [a.replace(" → ", "<br>→ ") for a in d["Aturan"]]
    fig = _batang_h(label, d["Train_Lift"].tolist(), teks, dict(color=d["Train_Lift"].tolist(), colorscale=SKALA), 1.85)
    return _tata(fig, 380, "Train Lift")
