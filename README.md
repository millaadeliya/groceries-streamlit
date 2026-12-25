# Dashboard Groceries Dataset (Streamlit)

Versi Streamlit dari dashboard R Shiny: Overview, EDA, ARM, Machine Learning, Hybrid Recommender, dan Kesimpulan.

## Menjalankan di komputer sendiri

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke streamlit.app

1. Buat repository GitHub, lalu unggah semua isi folder ini, termasuk `data/` dan folder tersembunyi `.streamlit/`.
2. Buka https://share.streamlit.io dan masuk dengan akun GitHub.
3. Klik **Create app**, pilih repository dan branch, lalu isi **Main file path** dengan `app.py`.
4. Tentukan alamat, misalnya `nama-kamu.streamlit.app`, lalu klik **Deploy**.

## Isi folder

| File | Fungsi |
|---|---|
| `app.py` | Halaman dan komponen tampilan (pengganti `ui.R` dan bagian output `server.R`) |
| `analisis.py` | Preprocessing, Apriori, evaluasi hibrida, simulasi keranjang |
| `grafik.py` | Semua grafik Plotly |
| `tema.py` | Palet terang/gelap dan CSS (pengganti palet di `global.R`) |
| `data/groceries_mentah.csv` | Salinan data yang dipakai hanya jika Google Sheets tidak bisa dibaca |

## Sumber data

Data dibaca dari sheet `mentah` (gid 0) lewat ekspor CSV, dan disimpan di cache selama 1 jam. Spreadsheet harus dibagikan ke
"Siapa saja yang memiliki link". Untuk mengganti spreadsheet, ubah `ID_SPREADSHEET` di `analisis.py`.

## Angka tetap dan angka yang dihitung

Metrik di halaman Machine Learning serta kartu KPI di halaman Hybrid Recommender dan Kesimpulan adalah angka tetap dari hasil
eksperimen. Tabel dan grafik di halaman Hybrid Recommender dihitung langsung oleh aplikasi memakai rumus skor dari `server.R`
(0,75 × popularitas produk + 0,25 × sinyal ARM), bukan model XGBoost.
