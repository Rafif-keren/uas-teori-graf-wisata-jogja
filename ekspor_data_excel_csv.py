"""
Mengekspor seluruh data olahan proyek UAS Teori Graf (Optimasi Rute Wisata Jogja)
ke dalam format Excel multi-sheet rapi (.xlsx) dan kumpulan file CSV (.csv)
siap buka di Microsoft Excel / Google Sheets maupun dilampirkan untuk dosen.

Output:
- output/Data_Analisis_Rute_Wisata_Jogja.xlsx
- output/data_olahan/*.csv
"""

import csv
import json
import os
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
CSV_DIR = os.path.join(OUTPUT_DIR, "data_olahan")
os.makedirs(CSV_DIR, exist_ok=True)


def write_csv(filename: str, headers: list, rows: list[list]):
    path = os.path.join(CSV_DIR, filename)
    # utf-8-sig (BOM) agar langsung terbuka rapi di Microsoft Excel Windows
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)
    return path


def style_sheet(ws, headers, rows, col_formats=None, highlight_cells=None, center_cols=None):
    col_formats = col_formats or {}
    highlight_cells = highlight_cells or {}
    center_cols = set(center_cols or [])

    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hdr_fill = PatternFill("solid", fgColor="1B2A4A")
    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10.5, color="1E293B")
    bold_font = Font(name="Calibri", size=10.5, bold=True, color="1B2A4A")
    zebra_fill = PatternFill("solid", fgColor="F8FAFC")

    ws.append(headers)
    for c_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c_idx)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 26

    for r_offset, row_vals in enumerate(rows, start=2):
        ws.append(row_vals)
        ws.row_dimensions[r_offset].height = 20
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=r_offset, column=c_idx)
            cell.font = bold_font if c_idx == 1 else body_font
            cell.border = border
            if r_offset % 2 == 1:
                cell.fill = zebra_fill
            if (r_offset, c_idx) in highlight_cells:
                fg, bold_c, txt_c = highlight_cells[(r_offset, c_idx)]
                cell.fill = PatternFill("solid", fgColor=fg)
                cell.font = Font(name="Calibri", size=10.5, bold=bold_c, color=txt_c)
            if c_idx in col_formats:
                cell.number_format = col_formats[c_idx]
            if c_idx in center_cols:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif isinstance(val, (int, float)):
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    ws.freeze_panes = "B2"
    # Auto-fit column widths with clean padding
    for c_idx in range(1, len(headers) + 1):
        max_len = max(
            len(str(ws.cell(row=r, column=c_idx).value or ""))
            for r in range(1, len(rows) + 2)
        )
        ws.column_dimensions[get_column_letter(c_idx)].width = min(max(max_len + 4, 11), 54)


def main():
    with open(os.path.join(OUTPUT_DIR, "hasil_analisis.json"), encoding="utf-8") as f:
        data = json.load(f)

    dests = data["destinations"]
    D = data["dist_matrix_km"]
    T = data["time_matrix_min"]
    osm = data["osm_stats"]
    res = data["results"]

    wb = openpyxl.Workbook()

    # -------------------------------------------------------------------------
    # SHEET 1: 10 Destinasi Wisata Yogyakarta (dari Kaggle)
    # -------------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "10_Destinasi_Wisata"
    h1 = [
        "Kode", "Place_Id", "Nama Destinasi", "Nama Singkat", "Kategori",
        "Rating", "Harga Tiket (Rp)", "Latitude", "Longitude",
        "OSM Node ID", "Jarak Snap (m)", "Peran"
    ]
    r1 = [
        [
            d["code"], d["place_id"], d["name"], d["short_name"], d["category"],
            d["rating"], d["price"], d["lat"], d["lon"],
            d["osm_node"], d["snap_dist_m"],
            "Start & Finish (Depot)" if i == 0 else "Tujuan Wisata"
        ]
        for i, d in enumerate(dests)
    ]
    hl1 = {(2, c): ("FEE2E2", True, "991B1B") for c in range(1, len(h1) + 1)}
    style_sheet(ws1, h1, r1, col_formats={6: "0.0", 7: "#,##0", 8: "0.00000", 9: "0.00000", 11: "0.0"},
                highlight_cells=hl1, center_cols=[1, 2, 6, 12])
    write_csv("01_10_destinasi_wisata_jogja.csv", h1, r1)

    # -------------------------------------------------------------------------
    # SHEET 2: Matriks Jarak Dijkstra 10x10 (km)
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("Matriks_Jarak_km")
    h2 = ["Asal \\ Tujuan (km)"] + [f"{d['code']} {d['short_name']}" for d in dests]
    r2 = [[f"{dests[i]['code']} {dests[i]['short_name']}"] + [D[i][j] for j in range(len(dests))] for i in range(len(dests))]

    # Cari 3 pasangan paling asimetris untuk disorot merah muda
    all_pairs = []
    n = len(dests)
    for i in range(n):
        for j in range(i + 1, n):
            diff = round(abs(D[i][j] - D[j][i]), 2)
            all_pairs.append((diff, i, j, D[i][j], D[j][i], T[i][j], T[j][i]))
    all_pairs.sort(reverse=True)
    top3_coords = set()
    for _, i, j, *_ in all_pairs[:3]:
        top3_coords.add((i + 2, j + 2))
        top3_coords.add((j + 2, i + 2))

    hl2 = {}
    for i in range(n):
        hl2[(i + 2, i + 2)] = ("E2E8F0", True, "64748B")
    for rc in top3_coords:
        hl2[rc] = ("FEE2E2", True, "B91C1C")
    fmt2 = {c: "0.00" for c in range(2, n + 2)}
    style_sheet(ws2, h2, r2, col_formats=fmt2, highlight_cells=hl2)
    write_csv("02_matriks_jarak_dijkstra_km.csv", h2, r2)

    # -------------------------------------------------------------------------
    # SHEET 3: Matriks Waktu Dijkstra 10x10 (menit)
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("Matriks_Waktu_mnt")
    h3 = ["Asal \\ Tujuan (menit)"] + [f"{d['code']} {d['short_name']}" for d in dests]
    r3 = [[f"{dests[i]['code']} {dests[i]['short_name']}"] + [T[i][j] for j in range(len(dests))] for i in range(len(dests))]
    hl3 = {(i + 2, i + 2): ("E2E8F0", True, "64748B") for i in range(n)}
    style_sheet(ws3, h3, r3, col_formats={c: "0.00" for c in range(2, n + 2)}, highlight_cells=hl3)
    write_csv("03_matriks_waktu_dijkstra_menit.csv", h3, r3)

    # -------------------------------------------------------------------------
    # SHEET 4: Analisis Asimetri Jalan Satu Arah (Semua 45 Pasangan)
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("Asimetri_1_Arah")
    h4 = [
        "Peringkat", "Simpul A", "Simpul B",
        "Jarak A->B (km)", "Jarak B->A (km)", "Selisih Jarak |Δ| (km)",
        "Waktu A->B (mnt)", "Waktu B->A (mnt)", "Status Asimetri (>50 m)"
    ]
    r4 = []
    hl4 = {}
    for rank, (diff, i, j, dij, dji, tij, tji) in enumerate(all_pairs, 1):
        status = "Asimetris" if diff > 0.05 else "Hampir Simetris"
        r4.append([
            rank,
            f"{dests[i]['code']} {dests[i]['short_name']}",
            f"{dests[j]['code']} {dests[j]['short_name']}",
            dij, dji, diff, tij, tji, status,
        ])
        if rank <= 3:
            for c in range(1, len(h4) + 1):
                hl4[(rank + 1, c)] = ("FEE2E2", True, "991B1B")
    style_sheet(ws4, h4, r4,
                col_formats={4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "0.00"},
                highlight_cells=hl4, center_cols=[1, 9])
    write_csv("04_asimetri_jalan_satu_arah.csv", h4, r4)

    # -------------------------------------------------------------------------
    # SHEET 5: Perbandingan 5 Strategi / Skenario Rute
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("Perbandingan_Skenario")
    naive = res["naive_rating"]
    nn = res["nn_distance"]
    opt_d = res["tsp_exact_distance"]
    opt_t = res["tsp_exact_time"]
    rev = res["tsp_reverse_direction"]

    h5 = [
        "Strategi / Skenario", "Urutan Simpul", "Total Jarak (km)",
        "Hemat Jarak vs Naif (%)", "Waktu Tempuh (menit)", "Hemat Waktu vs Naif (%)",
        "Estimasi BBM (Liter)", "Biaya BBM (Rp)", "Waktu Komputasi TSP (ms)"
    ]
    r5 = [
        [
            "1. Urutan Naif (Rating Tertinggi)", " -> ".join(naive["tour_codes"]),
            naive["dist_km"], 0.0, naive["time_min"], 0.0,
            naive["fuel_liter"], naive["fuel_cost_idr"], "-"
        ],
        [
            "2. TSP Nearest Neighbor O(n^2)", " -> ".join(nn["tour_codes"]),
            nn["dist_km"], round((1 - nn["dist_km"] / naive["dist_km"]) * 100, 1),
            nn["time_min"], round((1 - nn["time_min"] / naive["time_min"]) * 100, 1),
            nn["fuel_liter"], nn["fuel_cost_idr"], nn["runtime_ms"]
        ],
        [
            "3. TSP Held-Karp — Skenario A (Hemat BBM)", " -> ".join(opt_d["tour_codes"]),
            opt_d["dist_km"], round((1 - opt_d["dist_km"] / naive["dist_km"]) * 100, 1),
            opt_d["time_min"], round((1 - opt_d["time_min"] / naive["time_min"]) * 100, 1),
            opt_d["fuel_liter"], opt_d["fuel_cost_idr"], opt_d["runtime_ms"]
        ],
        [
            "4. Kebalikan Arah Optimal (Searah Jarum Jam)", " -> ".join(rev["tour_codes"]),
            rev["dist_km"], round((1 - rev["dist_km"] / naive["dist_km"]) * 100, 1),
            rev["time_min"], round((1 - rev["time_min"] / naive["time_min"]) * 100, 1),
            round(rev["dist_km"] / 12.0, 2), int(round(rev["dist_km"] / 12.0 * 10000)), "-"
        ],
        [
            "5. TSP Held-Karp — Skenario B (Rute Tercepat)", " -> ".join(opt_t["tour_codes"]),
            opt_t["dist_km"], round((1 - opt_t["dist_km"] / naive["dist_km"]) * 100, 1),
            opt_t["time_min"], round((1 - opt_t["time_min"] / naive["time_min"]) * 100, 1),
            opt_t["fuel_liter"], opt_t["fuel_cost_idr"], opt_d["runtime_ms"]
        ],
        [
            "6. Benchmark: TSP Brute-Force O((n-1)!)", " -> ".join(opt_d["tour_codes"]),
            opt_d["dist_km"], round((1 - opt_d["dist_km"] / naive["dist_km"]) * 100, 1),
            opt_d["time_min"], round((1 - opt_d["time_min"] / naive["time_min"]) * 100, 1),
            opt_d["fuel_liter"], opt_d["fuel_cost_idr"], opt_d["bruteforce_ms"]
        ],
    ]
    hl5 = {
        **{(4, c): ("E6F6F4", True, "0F766E") for c in range(1, len(h5) + 1)},
        **{(6, c): ("DBEAFE", True, "1D4ED8") for c in range(1, len(h5) + 1)},
    }
    style_sheet(ws5, h5, r5,
                col_formats={3: "0.00", 4: "0.0", 5: "0.0", 6: "0.0", 7: "0.00", 8: "#,##0"},
                highlight_cells=hl5)
    write_csv("05_perbandingan_skenario.csv", h5, r5)

    # -------------------------------------------------------------------------
    # SHEET 6: Rincian 10 Segmen Rute Optimal (Skenario A)
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet("Segmen_Rute_Optimal")
    h6 = [
        "Langkah", "Kode Asal", "Destinasi Asal", "Kode Tujuan", "Destinasi Tujuan",
        "Jarak Segmen (km)", "Waktu Segmen (mnt)", "Akumulasi Jarak (km)", "Akumulasi Waktu (mnt)"
    ]
    r6 = [
        [
            seg["step"], seg["from_code"], seg["from_name"], seg["to_code"], seg["to_name"],
            seg["dist_km"], seg["time_min"], seg["cum_dist_km"], seg["cum_time_min"]
        ]
        for seg in opt_d["segments"]
    ]
    style_sheet(ws6, h6, r6,
                col_formats={6: "0.00", 7: "0.0", 8: "0.00", 9: "0.0"},
                center_cols=[1, 2, 4])
    write_csv("06_segmen_rute_optimal.csv", h6, r6)

    # -------------------------------------------------------------------------
    # SHEET 7: Statistik Graf OSM & Link Database Publik
    # -------------------------------------------------------------------------
    ws7 = wb.create_sheet("Info_Graf_&_Link_DB")
    h7 = ["Parameter / Sumber", "Nilai / Link Publik"]
    r7 = [
        ["Anggota Kelompok (TI J 2025)", "Labib Nur Hidayat (25051130044), Roihan Anwar (25051130047), Rafif Athallah Pratama (25051130055), Hanu Hermawan (25051130083)"],
        ["Repositori GitHub Kelompok", "https://github.com/Rafif-keren/uas-teori-graf-wisata-jogja"],
        ["Dataset 1 (Destinasi Wisata)", "Indonesia Tourism Destination (Kaggle - aprabowo)"],
        ["Link Kaggle Resmi", "https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination"],
        ["Mirror Raw CSV (GitHub)", "https://raw.githubusercontent.com/halowisata/ViVe-Machine-Learning-Flask/HEAD/datasets/raw/tourism_with_id.csv"],
        ["Dataset 2 (Jaringan Jalan)", "OpenStreetMap (OSM) Kota Yogyakarta & Sekitarnya (Lisensi ODbL)"],
        ["Link OpenStreetMap", "https://www.openstreetmap.org/"],
        ["Link Ekstrak Pulau Jawa (Geofabrik)", "https://download.geofabrik.de/asia/indonesia.html"],
        ["Endpoint Overpass API", "https://overpass.openstreetmap.fr/api/interpreter"],
        ["Bounding Box OSM", "(-7.836, 110.346, -7.746, 110.420)"],
        ["Total Ruas Jalan (Ways) OSM", osm["total_ways"]],
        ["Total Ruas Satu Arah (One-Way Ways)", osm["oneway_ways"]],
        ["Graf Mentah — Jumlah Simpul |V|", osm["raw_nodes"]],
        ["Graf Mentah — Jumlah Sisi |E|", osm["raw_edges"]],
        ["Graf Aktif (LSCC) — Jumlah Simpul |V|", osm["lscc_nodes"]],
        ["Graf Aktif (LSCC) — Jumlah Sisi Berarah |E|", osm["lscc_edges"]],
        ["Graf Aktif (LSCC) — Sisi Satu Arah", osm["oneway_edges_lscc"]],
        ["Pasangan Destinasi Asimetris (>50 m)", f"{data['asymmetry_count']} dari 45 pasangan"],
        ["Asumsi Konsumsi BBM", "12 km/liter · Harga Pertalite Rp 10.000/liter"],
    ]
    style_sheet(ws7, h7, r7)

    xlsx_path = os.path.join(OUTPUT_DIR, "Data_Analisis_Rute_Wisata_Jogja.xlsx")
    wb.save(xlsx_path)
    print(f"SAVED EXCEL -> {xlsx_path} ({os.path.getsize(xlsx_path)/1024:.1f} KB, 7 sheets)")
    print(f"SAVED 6 CSVs -> {CSV_DIR}")


if __name__ == "__main__":
    main()
