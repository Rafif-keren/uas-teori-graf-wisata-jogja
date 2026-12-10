# Optimasi Rute Wisata Sehari (*One-Day Trip*) Kota Yogyakarta
**Tugas Final Project UAS — Teori Graf dan Aplikasinya (`TIN 6227`)**  
Program Studi Teknologi Informasi · Universitas Negeri Yogyakarta · Semester 3 (`TI J 2025`)

### Anggota Kelompok
| Nama | NIM |
| :--- | :---: |
| Labib Nur Hidayat | `25051130044` |
| Roihan Anwar | `25051130047` |
| Rafif Athallah Pratama | `25051130055` |
| Hanu Hermawan | `25051130083` |

Proyek ini memodelkan jaringan jalan aktual **Kota Yogyakarta** dari **OpenStreetMap** sebagai **Graf Berarah Berbobot** (*Directed Weighted Graph*), menghitung matriks lintasan terpendek antar **10 destinasi ikonik Yogyakarta** (dari dataset publik Kaggle) menggunakan **Algoritma Dijkstra (Min-Heap)**, dan menentukan urutan kunjungan keliling optimal menggunakan **Asymmetric Travelling Salesperson Problem (Held-Karp Dynamic Programming)**.

---

## Ringkasan Hasil Utama

| Strategi / Skenario | Total Jarak | Hemat Jarak | Waktu Tempuh | Hemat Waktu | Estimasi BBM | Runtime TSP |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Urutan Naif (Rating Tertinggi)** | 52,96 km | Baseline | 123,2 mnt | Baseline | 4,41 L (Rp 44.136) | — |
| **2. TSP Nearest Neighbor** `O(n²)` | 40,94 km | -22,7% | 102,9 mnt | -16,5% | 3,41 L (Rp 34.116) | 0,020 ms |
| **3. TSP Held-Karp — Skenario A (Hemat BBM)** | **37,90 km** | **-28,4%** | 99,0 mnt | -19,6% | **3,16 L (Rp 31.580)** | **3,14 ms** |
| **4. Kebalikan Arah Optimal (Searah Jarum Jam)** | 38,93 km | +1,04 km* | 101,8 mnt | -17,4% | 3,24 L | — |
| **5. TSP Held-Karp — Skenario B (Rute Tercepat)** | 39,81 km | -24,8% | **78,6 mnt** | **-36,2%** | 3,32 L (Rp 33.175) | 3,14 ms |
| **6. Benchmark: Brute-Force Permutasi** `O((n-1)!)` | 37,90 km | Identik | 99,0 mnt | Identik | 3,16 L | 433,7 ms (138× lambat) |

*\*Membalik arah putaran rute yang sama menambah **+1,04 km** karena melawan arus jalan satu arah di koridor Jl. Malioboro.*

- **Urutan Rute Optimal (Start & Finish `V0`):**  
  `V0` Tugu Pal Putih → `V7` Kawasan Malioboro → `V1` Keraton Yogyakarta → `V3` Taman Sari → `V5` Desa Wisata Code → `V9` Bendung Lepen → `V4` Gembira Loka Zoo → `V8` Embung Tambakboyo → `V6` Monumen Yogya Kembali → `V2` Sindu Kusuma Edupark → `V0` Tugu Pal Putih.
- **Statistik Graf OpenStreetMap (LSCC):** `|V| = 46.565` simpul jalan · `|E| = 94.051` sisi berarah (**6.471 sisi satu arah**).
- **Bukti Asimetri:** **35 dari 45 pasangan destinasi** memiliki selisih jarak pergi-pulang `> 50 m` (terbesar: Malioboro ↔ Taman Sari `2,48 km` vs `4,00 km`, selisih `1,52 km`).

---

## Visualisasi Hasil Analisis

### 1. Peta Jaringan Jalan OpenStreetMap & 10 Destinasi Wisata
![Peta Jaringan Jalan OSM Yogyakarta](output/fig1_peta_jaringan_osm.png)

### 2. Matriks Jarak Asimetris 10×10 (Hasil Dijkstra) & Graf Sirkuit Hamilton (TSP)
![Matriks Jarak Dijkstra](output/fig2_matriks_jarak_dijkstra.png)
![Graf Abstrak TSP](output/fig3_graf_abstrak_tsp.png)

### 3. Perbandingan Rute Aktual (Naif vs Optimal) & Dilema BBM vs Waktu
![Perbandingan Peta Rute Yogyakarta](output/fig4_peta_rute_perbandingan.png)
![Evaluasi Skenario dan Benchmark](output/fig5_perbandingan_skenario.png)

---

## Sumber Database & Struktur Berkas

### Dataset Publik Asli
1. **Indonesia Tourism Destination (Kaggle — `aprabowo`):**  
   https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination  
   Salinan lokal: [`data/tourism_with_id.csv`](data/tourism_with_id.csv)
2. **OpenStreetMap — Jaringan Jalan Kota Yogyakarta (Lisensi ODbL):**  
   https://www.openstreetmap.org/ · Ekstrak Pulau Jawa: https://download.geofabrik.de/asia/indonesia.html  
   Salinan lokal (Overpass API): [`data/yogyakarta_roads_osm.json`](data/yogyakarta_roads_osm.json)

### Data Olahan & Berkas Presentasi
- **Excel Multi-Sheet (7 Sheet):** [`output/Data_Analisis_Rute_Wisata_Jogja.xlsx`](output/Data_Analisis_Rute_Wisata_Jogja.xlsx)
- **CSV Olahan:** [`output/data_olahan/`](output/data_olahan/) (`10 destinasi`, `matriks jarak`, `matriks waktu`, `asimetri 1-arah`, `perbandingan skenario`, `segmen rute optimal`)
- **Slide Akademik Pengumpulan:** [`output/Presentasi_UAS_Teori_Graf_Wisata_Jogja.pptx`](output/Presentasi_UAS_Teori_Graf_Wisata_Jogja.pptx) & [`.pdf`](output/Presentasi_UAS_Teori_Graf_Wisata_Jogja.pdf)
- **Presentasi HTML 3D Interaktif (Three.js):** [`output/Presentasi_Interaktif_Wisata_Jogja.html`](output/Presentasi_Interaktif_Wisata_Jogja.html)
- **Panduan Data Terpadu (PDF 6 Halaman):** [`output/Panduan_Data_Presentasi_UAS_Teori_Graf.pdf`](output/Panduan_Data_Presentasi_UAS_Teori_Graf.pdf)
- **Daftar Link Database:** [`LINK_DATABASE.txt`](LINK_DATABASE.txt)

---

## Cara Menjalankan Program

```bash
pip install -r requirements.txt
python analisis_rute_wisata_jogja.py
```

Program utama [`analisis_rute_wisata_jogja.py`](analisis_rute_wisata_jogja.py) akan membaca data di folder `data/`, membangun graf berarah berbobot OpenStreetMap (LSCC), menjalankan **Algoritma Dijkstra (Min-Heap)** serta **Asymmetric TSP (Held-Karp DP, Nearest Neighbor, & Brute-Force)**, lalu menghasilkan ringkasan `output/hasil_analisis.json` dan seluruh 5 visualisasi 300 DPI di folder `output/`.
