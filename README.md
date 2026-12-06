# E-Commerce Customer Segmentation & Retention Analysis

Analisis data e-commerce menggunakan **SQL (DuckDB), Python, Pandas, dan Streamlit** untuk memahami perilaku pelanggan melalui segmentasi **RFM (Recency, Frequency, Monetary)** serta mengukur retensi pelanggan menggunakan **Cohort Analysis**.

Proyek ini menggunakan Brazilian E-Commerce Public Dataset dari Olist. Hasil analisis disajikan melalui dashboard Streamlit yang menyediakan filter segmen pelanggan, KPI, grafik kontribusi nilai pembelian, heatmap retensi, kategori produk teratas, dan daftar pelanggan dengan nilai pembelian tertinggi.

## Tujuan dan Pertanyaan Bisnis

Proyek ini berusaha menjawab beberapa pertanyaan berikut:

1. Bagaimana pelanggan dapat dikelompokkan berdasarkan kapan terakhir bertransaksi, seberapa sering melakukan pesanan, dan nilai pembeliannya?
2. Segmen pelanggan mana yang memiliki jumlah pelanggan dan kontribusi nilai pembelian terbesar?
3. Seberapa banyak pelanggan yang kembali melakukan pembelian setelah transaksi pertama?
4. Kategori produk apa yang menghasilkan nilai penjualan item terbesar?
5. Pelanggan mana yang dapat diprioritaskan untuk program loyalitas atau kampanye pembelian ulang?

## Dataset

**Sumber:** [Brazilian E-Commerce Public Dataset by Olist — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

Dataset berisi data pesanan e-commerce di Brasil. Dalam hasil ekstraksi proyek ini, transaksi berstatus `delivered` dengan harga item yang tersedia dipertahankan.

### Cakupan data hasil ekstraksi

| Metrik                     |             Nilai |
| -------------------------- | ----------------: |
| Customer unik              |            93.358 |
| Pesanan unik               |            96.478 |
| Baris item transaksi       |           110.197 |
| Kategori produk            |                72 |
| Kota customer              |             4.085 |
| Negara bagian customer     |                27 |
| Tanggal transaksi pertama  | 15 September 2016 |
| Tanggal transaksi terakhir |   29 Agustus 2018 |

File CSV sumber ditempatkan di `data/raw/`. File yang digunakan langsung oleh query SQL adalah:

- `olist_orders_dataset.csv`
- `olist_customers_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_products_dataset.csv`
- `product_category_name_translation.csv`

File hasil ekstraksi dan analisis disimpan di `data/processed/`.

## Alur Analisis

### 1. SQL Data Extraction dengan DuckDB

Notebook `01_sql_data_extraction.ipynb` menggabungkan tabel pesanan, customer, item pesanan, produk, dan terjemahan kategori produk.

Proses query mencakup:

- Menggabungkan tabel menggunakan `LEFT JOIN`.
- Mempertahankan pesanan dengan status `delivered`.
- Memastikan `price` tersedia.
- Mengubah kategori yang tidak memiliki terjemahan menjadi `other` menggunakan `COALESCE`.
- Menyimpan hasil gabungan ke `data/processed/olist_clean_transactions.csv`.

### 2. RFM Analysis dengan Pandas

Notebook `02_rfm_and_cohort_analysis.ipynb` menghitung tiga metrik utama pada tingkat customer:

| Metrik              | Definisi dalam proyek                                                                                                                                     |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Recency**   | Jumlah hari dari tanggal snapshot sampai tanggal pembelian terakhir customer. Snapshot ditetapkan satu hari setelah tanggal transaksi maksimum pada data. |
| **Frequency** | Jumlah pesanan unik (`order_id`) dari customer.                                                                                                         |
| **Monetary**  | Total `price` item yang dibeli customer.                                                                                                                |

**Catatan:** Monetary pada proyek ini merupakan penjumlahan harga item (`price`), bukan total pembayaran. Nilai tersebut tidak memasukkan `freight_value` atau komponen pembayaran lainnya.

#### Skema scoring

- **Recency:** dibagi menjadi empat kelompok kuartil; customer yang lebih baru bertransaksi memperoleh skor lebih tinggi.
- **Monetary:** dibagi menjadi empat kelompok kuartil; nilai pembelian lebih tinggi memperoleh skor lebih tinggi.
- **Frequency:** 1 pesanan mendapat skor 1, 2 pesanan mendapat skor 2, dan 3 pesanan atau lebih mendapat skor 3.

#### Aturan segmentasi

| Segmen                 | Aturan pada kode                                                                          |
| ---------------------- | ----------------------------------------------------------------------------------------- |
| Champions              | `r_score >= 3`, `f_score >= 2`, dan `m_score >= 3`                                  |
| Loyal / Repeat Buyer   | `f_score >= 2`, selain customer yang sudah masuk Champions                              |
| New / Promising Buyers | `r_score >= 3` dan `f_score == 1`, selain customer yang sudah masuk segmen sebelumnya |
| Hibernating / Lost     | Customer yang tidak memenuhi aturan di atas                                               |

Hasil RFM disimpan di `data/processed/olist_rfm_segments.csv`.

### 3. Cohort Retention Analysis

Analisis cohort mengelompokkan customer berdasarkan bulan pembelian pertama. Setiap pembelian berikutnya dihitung berdasarkan jumlah bulan sejak bulan pertama tersebut.

- `cohort_month` menunjukkan bulan pembelian pertama customer.
- `cohort_index = 0` menunjukkan bulan pembelian pertama.
- Retention dihitung dari jumlah customer unik yang aktif pada suatu bulan dibandingkan ukuran cohort awal.
- Hasil dikalikan 100, sehingga nilai disimpan dalam skala persentase.

Hasil cohort disimpan di `data/processed/olist_cohort_retention.csv` dan divisualisasikan sebagai heatmap.

### 4. Interactive Dashboard dengan Streamlit

Dashboard pada `src/app.py` menampilkan:

- Filter segmen customer.
- KPI jumlah customer, total nilai pembelian item, rata-rata nilai pembelian per customer, dan repeat purchase rate.
- Jumlah customer per segmen.
- Kontribusi nilai pembelian per segmen.
- Heatmap monthly cohort retention untuk cohort tahun 2017.
- Sepuluh kategori produk berdasarkan total harga item.
- Sepuluh customer dengan total nilai pembelian tertinggi pada filter segmen yang dipilih.
- Ringkasan temuan dan rekomendasi bisnis.

## Hasil Utama

### Distribusi RFM

| Segmen                 | Jumlah customer | Persentase customer | Rata-rata monetary (R$) | Kontribusi monetary |
| ---------------------- | --------------: | ------------------: | ----------------------: | ------------------: |
| New / Promising Buyers |          45.298 |              48,52% |                  138,14 |              47,33% |
| Hibernating / Lost     |          45.259 |              48,48% |                  137,77 |              47,16% |
| Champions              |           1.316 |               1,41% |                  299,87 |               2,98% |
| Loyal / Repeat Buyer   |           1.485 |               1,59% |                  224,76 |               2,52% |

### Temuan penting

1. **Pelanggan yang belum melakukan pembelian ulang masih mendominasi.** Segmen New / Promising Buyers berisi 45.298 customer atau sekitar 48,52% dari seluruh customer.
2. **Repeat purchase rate relatif rendah.** Sebanyak 2.801 customer memiliki lebih dari satu pesanan, setara dengan sekitar 3,00% dari 93.358 customer.
3. **Pelanggan repeat memiliki nilai pembelian rata-rata lebih tinggi.** Jika segmen Champions dan Loyal / Repeat Buyer digabung, rata-rata monetary-nya sekitar **R$260,05 per customer**, dibandingkan sekitar **R$137,96** pada customer dengan satu pesanan. Perbandingannya sekitar 1,88 kali.
4. **Retensi bulan pertama pada cohort 2017 rendah.** Nilai Month 1 berada pada kisaran sekitar 0,18%–0,72%, dengan rata-rata sederhana 12 cohort sekitar 0,49%.
5. **Kategori dengan total harga item tertinggi** adalah `health_beauty` (sekitar R$1,23 juta), `watches_gifts` (sekitar R$1,17 juta), dan `bed_bath_table` (sekitar R$1,02 juta).

Nilai kategori dihitung dari penjumlahan kolom `price` pada baris item transaksi. Nilai tersebut tidak memasukkan ongkos kirim.

## Struktur Proyek

```text
ecommerce-rfm-analysis/
├── data/
│   ├── raw/                  # CSV sumber Olist (disiapkan secara lokal)
│   └── processed/
│       ├── olist_clean_transactions.csv
│       ├── olist_rfm_segments.csv
│       └── olist_cohort_retention.csv
├── notebooks/
│   ├── 01_sql_data_extraction.ipynb
│   └── 02_rfm_and_cohort_analysis.ipynb
├── src/
│   └── app.py                # Streamlit dashboard
├── requirements.txt
├── .gitignore
└── README.md
```

## Cara Menjalankan Proyek

### 1. Clone repository

```bash
git clone <URL-REPOSITORY>
cd ecommerce-rfm-analysis
```

### 2. Buat virtual environment dan install dependencies

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 3. Siapkan dataset

Unduh dataset dari [Kaggle — Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), lalu letakkan file CSV di folder `data/raw/` dengan nama file aslinya.

Pastikan lima file yang digunakan query SQL tersedia di `data/raw/`.

### 4. Jalankan notebook sesuai urutan

Jalankan Jupyter dari direktori `notebooks/` agar path relatif pada notebook mengarah ke folder data yang benar.

```bash
cd notebooks
jupyter notebook
```

Jalankan seluruh cell pada urutan berikut:

1. `01_sql_data_extraction.ipynb`
2. `02_rfm_and_cohort_analysis.ipynb`

Notebook pertama membuat file transaksi bersih. Notebook kedua menggunakan file tersebut untuk menghasilkan data RFM dan cohort.

### 5. Jalankan dashboard

Kembali ke direktori utama proyek, kemudian jalankan:

```bash
streamlit run src/app.py
```

Dashboard membaca tiga file hasil olahan dari `data/processed/`.

## Dependencies

Dependencies yang tercantum pada `requirements.txt`:

- pandas
- numpy
- duckdb
- matplotlib
- seaborn
- plotly
- streamlit
- jupyter

Install semua dependencies dengan `python -m pip install -r requirements.txt`.

## Tools & Skills

`SQL` · `DuckDB` · `Python` · `Pandas` · `Data Cleaning` · `RFM Analysis` · `Cohort Analysis` · `Data Visualization` · `Plotly` · `Streamlit`

---

**Catatan:** Hasil dan insight di README ini merujuk pada file notebook serta CSV hasil olahan yang terdapat dalam arsip proyek. Angka dapat berubah apabila dataset sumber atau aturan preprocessing diperbarui.
