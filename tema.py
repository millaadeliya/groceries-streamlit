"""Palet warna Modern Retail Analytics (terang & gelap) serta CSS aplikasi."""

TERANG = dict(
    bg="#eef3f8", sidebar="#102027", sidebar_box="#1b365d", sidebar_act="#e69500",
    card="#d7e2ee", card_head="#b8cae0", card_alt="#c8d6e6", border="#a6bad1",
    header="linear-gradient(90deg,#102027 0%,#162b3d 50%,#1b365d 100%)",
    grad=["linear-gradient(135deg,#dce6f2,#c3d6ec)", "linear-gradient(135deg,#fef0d5,#fde0a6)",
          "linear-gradient(135deg,#d5efef,#b2dfdf)", "linear-gradient(135deg,#fee2e2,#fecaca)"],
    step=["linear-gradient(135deg,#bfdbfe,#93c5fd)", "linear-gradient(135deg,#fef0d5,#fde0a6)",
          "linear-gradient(135deg,#ccf0ee,#99e2de)", "linear-gradient(135deg,#ede9fe,#ddd6fe)",
          "linear-gradient(135deg,#fee2e2,#fecaca)"],
    teks="#102027", redup="#3d5a73", aksen=["#1b365d", "#e69500", "#008080", "#b91c1c"],
    aktif="#008080", tombol="linear-gradient(135deg,#004d40,#008080)",
    tombol_hover="linear-gradient(135deg,#00332b,#006666)",
    th_bg="#1b365d", th_teks="#ffffff", hover="#b8d8d8", penting="#1b365d", status_ok="#006666",
    peringatan="#8f5400", bahaya="#b91c1c",
)
GELAP = dict(
    bg="#05090d", sidebar="#04070a", sidebar_box="#0c141c", sidebar_act="#ffb300",
    card="#0e1822", card_head="#162636", card_alt="#12202e", border="#1f3448",
    header="linear-gradient(90deg,#050a0f 0%,#09131d 50%,#0d1b2a 100%)",
    grad=["linear-gradient(135deg,#0d1b2e,#152b47)", "linear-gradient(135deg,#2b1b03,#4d3206)",
          "linear-gradient(135deg,#051f1f,#003830)", "linear-gradient(135deg,#2b0909,#591212)"],
    step=["linear-gradient(135deg,#0d1b2e,#152b47)", "linear-gradient(135deg,#2b1b03,#4d3206)",
          "linear-gradient(135deg,#051f1f,#003830)", "linear-gradient(135deg,#1e1b4b,#312e81)",
          "linear-gradient(135deg,#2b0909,#591212)"],
    teks="#e6edf5", redup="#9fb2c5", aksen=["#3b82f6", "#b26a00", "#0f766e", "#dc2626"],
    aktif="#005252", tombol="linear-gradient(135deg,#00403a,#006666)",
    tombol_hover="linear-gradient(135deg,#004d40,#007a7a)",
    th_bg="#091826", th_teks="#dbeafe", hover="#102c36", penting="#93c5fd", status_ok="#2dd4bf",
    peringatan="#ffb300", bahaya="#f87171",
)


def css(p: dict) -> str:
    grad = "".join(f".kpi.g{i}{{background:{g}}}" for i, g in enumerate(p["grad"], 1))
    step = "".join(f".s{i}{{background:{g}}}" for i, g in enumerate(p["step"], 1))
    return f"""<style>
/* Kanvas */
.stApp, [data-testid="stHeader"] {{background:{p['bg']}; color:{p['teks']}}}
[data-testid="stMainBlockContainer"] {{padding:3.6rem 1.6rem 3rem; max-width:1500px}}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp li,.stApp label {{color:inherit}}
.ikon {{font-family:"Material Symbols Rounded"; font-weight:400; font-style:normal; line-height:1;
  display:inline-block; white-space:nowrap; text-transform:none; letter-spacing:normal;
  font-feature-settings:"liga"; vertical-align:middle}}
[data-testid="stExpandSidebarButton"], [data-testid="stExpandSidebarButton"] * {{color:{p['teks']} !important}}

/* Header aplikasi */
.st-key-header {{background:{p['header']}; border-bottom:3px solid #008080; border-radius:12px;
  padding:10px 18px; box-shadow:0 4px 12px rgba(0,0,0,.25)}}
.judul-app {{color:#fff; font-weight:700; font-size:18px; display:flex; gap:10px; align-items:center}}
.judul-app .ikon {{color:#ffb300; font-size:24px}}
.st-key-toggle_tema button {{background:linear-gradient(135deg,#8f5400,#b26a00) !important; border:0; border-radius:20px}}
.st-key-toggle_tema button:hover {{background:linear-gradient(135deg,#6f4100,#8f5400) !important}}
.st-key-toggle_tema button * {{color:#fff !important; font-weight:700}}

/* Sidebar */
[data-testid="stSidebar"] {{background:{p['sidebar']}; border-right:1px solid {p['border']}}}
[data-testid="stSidebar"] [data-testid="stIconMaterial"] {{color:#f1f5f9}}
.label-seksi {{font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:.6px;
  color:#94a3b8; border-bottom:2px solid #008080; padding-bottom:4px}}
.info-sumber {{font-size:12px; line-height:1.5; color:#b6c4d4}}
[class*="st-key-nav_"] button {{background:{p['sidebar_box']}; border:1px solid rgba(255,255,255,.12);
  border-left:4px solid transparent; border-radius:8px; padding:10px 12px; justify-content:flex-start; text-align:left}}
[class*="st-key-nav_"] button > div {{justify-content:flex-start; width:100%}}
[class*="st-key-nav_"] button p {{color:#f1f5f9; font-size:13px; font-weight:600; line-height:1.35; white-space:normal; text-align:left}}
[class*="st-key-nav_"] button:hover, [class*="st-key-nav_aktif"] button {{background:{p['aktif']} !important;
  border-color:rgba(255,255,255,.12); border-left:4px solid {p['sidebar_act']} !important}}

/* Tombol aksi */
.st-key-btn_refresh button, .stDownloadButton button {{background:{p['tombol']} !important; border:0; border-radius:8px}}
.st-key-btn_refresh button:hover, .stDownloadButton button:hover {{background:{p['tombol_hover']} !important}}
.st-key-btn_refresh button *, .stDownloadButton button * {{color:#fff !important; font-weight:600; font-size:13px}}

/* Judul halaman */
.judul-hal {{font-size:24px; font-weight:800; line-height:1.25; color:{p['teks']}}}
.sub-hal {{font-size:14px; color:{p['redup']}; margin-top:4px}}

/* Kartu KPI */
.kpi-grid {{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:16px}}
.kpi {{border:1px solid {p['border']}; border-radius:12px; padding:16px 18px; color:{p['teks']};
  box-shadow:0 6px 16px rgba(16,32,39,.08)}}
.kpi-j {{font-size:15px; font-weight:700; line-height:1.35; margin-bottom:12px}}
.kpi-b {{display:flex; align-items:center; gap:14px}}
.kpi-i {{width:44px; height:44px; border-radius:10px; color:#fff; display:flex; align-items:center; justify-content:center; flex-shrink:0}}
.kpi-i .ikon {{font-size:24px}}
.kpi-n {{font-size:23px; font-weight:800; line-height:1.15; min-width:0; overflow-wrap:break-word}}
.kpi-n.kecil {{font-size:18px}}
.kpi-s {{font-size:12px; margin-top:8px; color:{p['redup']}}}
{grad}{step}
@media (max-width:1150px) {{.kpi-grid {{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media (max-width:640px) {{.kpi-grid {{grid-template-columns:1fr}} .judul-hal {{font-size:20px}}
  [data-testid="stMainBlockContainer"] {{padding:3.6rem .8rem 2rem}}}}

/* Kotak */
[class*="st-key-box_"] {{background:{p['card']}; border:1px solid {p['border']} !important; border-radius:12px !important;
  padding:0 14px 14px !important; color:{p['teks']}; overflow:hidden}}
.box-h {{margin:0 -14px; padding:12px 16px; background:{p['card_head']}; border-bottom:2px solid #008080;
  font-size:16px; font-weight:700; color:{p['teks']}; line-height:1.35}}
.box-f {{font-size:12px; color:{p['redup']}; line-height:1.5}}
.stPlotlyChart {{background:#fff; border-radius:8px; overflow:hidden}}
.info-tabel {{font-size:13px; font-weight:600; color:{p['teks']}; line-height:1.45}}
.info-tabel small {{display:block; font-size:12px; font-weight:400; color:{p['redup']}}}

/* Tabel */
.tbl-wrap {{overflow-x:auto; border:1px solid {p['border']}; border-radius:10px}}
table.tbl {{width:100%; border-collapse:collapse; font-size:13px; margin:0; color:{p['teks']}; border:0}}
table.tbl th {{background:{p['th_bg']}; color:{p['th_teks']} !important; font-weight:700; padding:9px 12px; text-align:left;
  white-space:nowrap; border:0; border-bottom:2px solid #008080}}
table.tbl td {{padding:8px 12px; border:0; border-bottom:1px solid {p['border']}; background:{p['card']}}}
table.tbl tr:nth-child(even) td {{background:{p['card_alt']}}}
table.tbl tr:hover td {{background:{p['hover']}}}
table.tbl .aturan {{white-space:nowrap}}
table.tbl .angka {{text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap}}
.tbl-info {{font-size:13px; color:{p['redup']}; padding-top:8px}}

/* Alur & kartu */
.alur {{display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:14px}}
@media (max-width:1000px) {{.alur {{grid-template-columns:repeat(auto-fit,minmax(160px,1fr))}}}}
.alur > div {{border:1px solid {p['border']}; border-radius:10px; padding:14px 12px; text-align:center; color:{p['teks']}}}
.alur .ikon {{font-size:28px}}
.alur b {{display:block; margin:8px 0 4px; font-size:14px}}
.alur span.k {{font-size:12px; color:{p['redup']}}}
.kartu {{border:1px solid {p['border']}; border-radius:10px; padding:12px; display:flex; gap:12px; color:{p['teks']}; font-size:12.5px; line-height:1.5}}
.kartu b {{display:block; font-size:14px; margin-bottom:2px}}
.kartu .no {{width:28px; height:28px; border-radius:50%; color:#fff; display:flex; align-items:center; justify-content:center; font-weight:700; flex-shrink:0}}
.kartu .bd {{width:38px; height:38px; border-radius:9px; color:#fff; display:flex; align-items:center; justify-content:center; flex-shrink:0}}
.kartu .bd .ikon {{font-size:21px}}
.tumpuk {{display:flex; flex-direction:column; gap:12px}}
.catatan {{border:1px solid {p['border']}; border-radius:8px; padding:14px; font-size:13px; line-height:1.55; color:{p['teks']}}}
.catatan ul {{margin:6px 0 0; padding-left:20px}} .catatan li {{font-size:13px; margin:0 0 4px}}
.konteks {{display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px}}
.konteks > div {{border:1px solid {p['border']}; border-radius:10px; padding:16px 8px; text-align:center; font-size:12px; font-weight:700; color:{p['teks']}}}
.konteks b {{display:block; font-size:23px; font-weight:800; margin-top:6px}}

/* Input */
[data-testid="stWidgetLabel"] p {{color:{p['teks']}; font-weight:600; font-size:12.5px}}
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"], .stSelectbox [role="group"],
.stMultiSelect [role="group"], .stTextInput input, .stNumberInput input, [data-testid="stNumberInputContainer"],
[data-testid="stNumberInputContainer"] button, [data-testid="stTextInputRootElement"]
  {{background:{p['card_head']} !important; color:{p['teks']} !important; border-color:{p['border']} !important}}
.stSelectbox input, .stMultiSelect input {{color:{p['teks']} !important; -webkit-text-fill-color:{p['teks']}}}
.stSelectbox svg, .stMultiSelect svg, .stNumberInput svg {{color:{p['teks']}}}
.stTextInput input::placeholder, .stMultiSelect input::placeholder {{color:{p['redup']} !important; -webkit-text-fill-color:{p['redup']}; opacity:1}}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-testid="stSelectboxVirtualDropdown"],
[data-testid="stMultiSelectDropdown"], [role="listbox"], [role="option"] {{background:{p['card']} !important; color:{p['teks']} !important}}
[role="option"]:hover, [role="option"][data-focused], [role="option"][aria-selected="true"] {{background:{p['hover']} !important}}
[role="option"] * {{color:{p['teks']} !important}}
[data-baseweb="tag"], .stMultiSelect [data-testid="stMultiSelectTag"] {{background:{p['aktif']} !important; color:#fff !important}}
[data-baseweb="tag"] * {{color:#fff !important}}
.stTabs [role="tab"] p {{color:{p['redup']}; font-weight:600}}
.stTabs [role="tab"][aria-selected="true"] p {{color:{p['teks']}; font-weight:700}}
</style>"""
