"""
Menggabungkan SELURUH data presentasi UAS Teori Graf menjadi SATU FILE PDF
yang rapi, lengkap, dan siap dibaca/dibagikan ke seluruh anggota kelompok:
  1. Ringkasan Eksekutif & Info Jadwal/Database Publik
  2. Tabel 10 Destinasi Wisata Yogyakarta & Statistik Graf OSM (LSCC)
  3. Matriks Jarak (km) & Matriks Waktu (menit) 10x10 + Bukti Asimetri 1-Arah
  4. Perbandingan 5 Strategi, Benchmark Kompleksitas & Rincian 10 Segmen Rute
  5. Seluruh 5 Visualisasi Analisis (Peta OSM, Heatmap, Graf TSP, Peta Rute, Grafik)
  6. Perangkat Lunak & Penjelasan Inti Algoritma (Dijkstra + Held-Karp)
  7. Panduan Bicara Slide-per-Slide (Target 10-15 Menit + Demo Interaktif)
  8. Daftar Kelemahan Analisis & Contekan Jawaban Q&A Dosen

Output: output/Panduan_Data_Presentasi_UAS_Teori_Graf.pdf
"""

import base64
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


def img_to_data_uri(filename: str) -> str:
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_handbook_html() -> str:
    with open(os.path.join(OUTPUT_DIR, "hasil_analisis.json"), encoding="utf-8") as f:
        data = json.load(f)

    dests = data["destinations"]
    D = data["dist_matrix_km"]
    T = data["time_matrix_min"]
    osm = data["osm_stats"]
    res = data["results"]
    naive = res["naive_rating"]
    nn = res["nn_distance"]
    opt_d = res["tsp_exact_distance"]
    opt_t = res["tsp_exact_time"]
    rev = res["tsp_reverse_direction"]
    n = len(dests)

    save_km = naive["dist_km"] - opt_d["dist_km"]
    save_pct = (1.0 - opt_d["dist_km"] / naive["dist_km"]) * 100.0
    save_time_a = naive["time_min"] - opt_d["time_min"]
    save_time_b = naive["time_min"] - opt_t["time_min"]
    save_time_b_pct = (1.0 - opt_t["time_min"] / naive["time_min"]) * 100.0
    speedup = opt_d["bruteforce_ms"] / opt_d["runtime_ms"]

    # 1. Tabel 10 destinasi
    dest_rows = []
    for i, d in enumerate(dests):
        cls = ' class="row-highlight"' if i == 0 else ""
        peran = "Start & Finish" if i == 0 else "Tujuan"
        dest_rows.append(
            f"<tr{cls}><td class='c mono b nw'>{d['code']}</td><td class='c mono nw'>{d['place_id']}</td>"
            f"<td class='b'>{d['name']}</td><td class='nw'>{d['category']}</td><td class='c mono nw'>{d['rating']:.1f}</td>"
            f"<td class='r mono nw'>Rp&nbsp;{d['price']:,}</td><td class='mono nw'>{d['lat']:.5f}, {d['lon']:.5f}</td>"
            f"<td class='r mono nw'>{d['snap_dist_m']} m</td><td class='c nw'>{peran}</td></tr>"
        )

    # 2. Pasangan asimetris
    pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            diff = round(abs(D[i][j] - D[j][i]), 2)
            pairs.append((diff, i, j, D[i][j], D[j][i], T[i][j], T[j][i]))
    pairs.sort(reverse=True)
    top3_set = set()
    for _, i, j, *_ in pairs[:3]:
        top3_set.add((i, j))
        top3_set.add((j, i))

    asym_rows = []
    for rank, (diff, i, j, dij, dji, tij, tji) in enumerate(pairs[:10], 1):
        cls = ' class="row-alert"' if rank <= 3 else ""
        asym_rows.append(
            f"<tr{cls}><td class='c mono b'>{rank}</td>"
            f"<td><b>{dests[i]['code']}</b> {dests[i]['short_name']}</td>"
            f"<td><b>{dests[j]['code']}</b> {dests[j]['short_name']}</td>"
            f"<td class='r mono'>{dij:.2f} km</td><td class='r mono'>{dji:.2f} km</td>"
            f"<td class='r mono b' style='color:#b91c1c;'>{diff:.2f} km</td>"
            f"<td class='r mono'>{tij:.1f} vs {tji:.1f} mnt</td></tr>"
        )

    # 3. Matriks 10x10 (Jarak & Waktu)
    def render_matrix_table(mat, unit, highlight_top3=False):
        hdr = "<tr><th>Asal \\ Tujuan (" + unit + ")</th>" + "".join(f"<th class='c'>{d['code']}</th>" for d in dests) + "</tr>"
        body = []
        for i in range(n):
            cells = [f"<td class='b' style='white-space:nowrap;'>{dests[i]['code']} {dests[i]['short_name']}</td>"]
            for j in range(n):
                if i == j:
                    cells.append("<td class='c mono diag'>0</td>")
                elif highlight_top3 and (i, j) in top3_set:
                    cells.append(f"<td class='c mono asym-cell'>{mat[i][j]:.2f}</td>")
                else:
                    cells.append(f"<td class='c mono'>{mat[i][j]:.2f}</td>")
            body.append("<tr>" + "".join(cells) + "</tr>")
        return f"<table class='mat-tbl'><thead>{hdr}</thead><tbody>{''.join(body)}</tbody></table>"

    mat_dist_html = render_matrix_table(D, "km", highlight_top3=True)
    mat_time_html = render_matrix_table(T, "menit", highlight_top3=False)

    # 4. Rincian 10 segmen optimal
    seg_rows = []
    for seg in opt_d["segments"]:
        seg_rows.append(
            f"<tr><td class='c mono b nw'>{seg['step']}</td>"
            f"<td><b>{seg['from_code']}</b> {seg['from_name']}</td>"
            f"<td><b>{seg['to_code']}</b> {seg['to_name']}</td>"
            f"<td class='r mono nw'>{seg['dist_km']:.2f} km</td>"
            f"<td class='r mono nw'>{seg['time_min']:.1f} mnt</td>"
            f"<td class='r mono b nw'>{seg['cum_dist_km']:.2f} km</td>"
            f"<td class='r mono nw'>{seg['cum_time_min']:.1f} mnt</td></tr>"
        )

    # 5. Embedded images
    figs = {
        f"fig{k}": img_to_data_uri(name)
        for k, name in [
            (1, "fig1_peta_jaringan_osm.png"),
            (2, "fig2_matriks_jarak_dijkstra.png"),
            (3, "fig3_graf_abstrak_tsp.png"),
            (4, "fig4_peta_rute_perbandingan.png"),
            (5, "fig5_perbandingan_skenario.png"),
        ]
    }

    html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>Panduan &amp; Data Lengkap Presentasi UAS Teori Graf — Wisata Yogyakarta</title>
<style>
@page {{
    size: A4 portrait;
    margin: 11mm 12mm 12mm 12mm;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    color: #1e293b;
    font-size: 8.7pt;
    line-height: 1.38;
    background: #ffffff;
}}
.cover-banner {{
    background: linear-gradient(135deg, #122038 0%, #1b365d 60%, #0f766e 100%);
    color: #ffffff;
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 10px;
}}
.cover-kicker {{
    font-size: 7.8pt;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #5eead4;
    margin-bottom: 4px;
}}
.cover-banner h1 {{
    font-size: 16.5pt;
    line-height: 1.18;
    margin-bottom: 4px;
}}
.cover-banner p {{
    font-size: 8.8pt;
    color: #dbeafe;
}}
.kpi-strip {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 7px;
    margin-bottom: 10px;
}}
.kpi-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-top: 3px solid #0f766e;
    border-radius: 7px;
    padding: 6px 9px;
}}
.kpi-box.amber {{ border-top-color: #d97706; }}
.kpi-box.blue {{ border-top-color: #2563eb; }}
.kpi-box.coral {{ border-top-color: #dc2626; }}
.kpi-val {{ font-size: 13pt; font-weight: 800; color: #0f172a; }}
.kpi-lbl {{ font-size: 7.4pt; color: #475569; font-weight: 600; margin-top: 2px; line-height: 1.3; }}

h2 {{
    font-size: 11.2pt;
    color: #1b2a4a;
    border-bottom: 2px solid #0f766e;
    padding-bottom: 2.5px;
    margin: 10px 0 6px 0;
    break-after: avoid;
    page-break-after: avoid;
}}
h3 {{
    font-size: 9.4pt;
    color: #0f766e;
    margin: 5px 0 4px 0;
    break-after: avoid;
    page-break-after: avoid;
}}
p {{ margin-bottom: 4.5px; }}
ul, ol {{ margin: 3px 0 5px 16px; }}
li {{ margin-bottom: 2px; }}

table {{
    width: 100%;
    border-collapse: collapse;
    margin: 4px 0 7px 0;
    font-size: 7.9pt;
}}
th {{
    background: #1b2a4a;
    color: #ffffff;
    padding: 4px 5px;
    text-align: left;
    font-weight: 700;
    border: 1px solid #1b2a4a;
}}
td {{
    padding: 3.2px 5px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
}}
tbody tr:nth-child(even) {{ background: #f8fafc; }}
tr.row-highlight {{ background: #fee2e2 !important; }}
tr.row-optimal {{ background: #e6f6f4 !important; font-weight: 700; color: #0f766e; }}
tr.row-blue {{ background: #dbeafe !important; font-weight: 700; color: #1d4ed8; }}
tr.row-alert {{ background: #fef2f2 !important; }}
.c {{ text-align: center; }}
.r {{ text-align: right; }}
.b {{ font-weight: 700; }}
.nw {{ white-space: nowrap; }}
.mono {{ font-family: Consolas, 'Courier New', monospace; font-size: 7.4pt; }}

table.mat-tbl {{ font-size: 7.4pt; }}
table.mat-tbl th, table.mat-tbl td {{ padding: 3px 4px; }}
table.cmp-tbl {{ font-size: 7.5pt; }}
table.cmp-tbl th, table.cmp-tbl td {{ padding: 3.2px 4.5px; }}
td.diag {{ background: #e2e8f0; color: #64748b; font-weight: 700; }}
td.asym-cell {{ background: #fee2e2; color: #b91c1c; font-weight: 800; }}

.two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 9px;
}}
.two-col.algo-grid {{
    grid-template-columns: 0.90fr 1.10fr;
}}
.info-card {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 7px 10px;
    break-inside: avoid;
}}
.info-card .mono {{ font-size: 7.0pt; word-break: break-all; }}
.qa-card {{
    background: #f8fafc;
    border-left: 3.5px solid #0f766e;
    border-top: 1px solid #e2e8f0;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    border-radius: 5px;
    padding: 5.5px 9px;
    margin-bottom: 5px;
    font-size: 8.3pt;
    line-height: 1.34;
    break-inside: avoid;
}}
.qa-q {{ font-weight: 700; color: #1b2a4a; margin-bottom: 2px; }}
.qa-a {{ color: #334155; }}
.code-box {{
    background: #0f172a;
    color: #e2e8f0;
    font-family: Consolas, 'Courier New', monospace;
    font-size: 6.9pt;
    line-height: 1.35;
    padding: 7px 10px;
    border-radius: 7px;
    white-space: pre-wrap;
    break-inside: avoid;
    margin: 0;
}}
.fig-box {{
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 5px 7px;
    margin: 6px 0;
    text-align: center;
    background: #ffffff;
    break-inside: avoid;
}}
.fig-box img {{
    max-width: 100%;
    object-fit: contain;
}}
.fig-box.fig-2up img {{ max-height: 102mm; }}
.fig-box.fig-3up img {{ max-height: 73mm; }}
.fig-cap {{
    font-size: 7.7pt;
    color: #475569;
    font-style: italic;
    margin-top: 3px;
}}
.page-break {{ page-break-before: always; break-before: page; }}
.avoid-break {{ break-inside: avoid; }}
</style>
</head>
<body>

<!-- ==================== HALAMAN 1: RINGKASAN & 10 DESTINASI ==================== -->
<div class="cover-banner">
    <div class="cover-kicker">DOKUMEN DATA TERPADU PRESENTASI · FINAL PROJECT UAS TEORI GRAF (TIN 6227 · TI J 2025)</div>
    <h1>Optimasi Rute Wisata Sehari (One-Day Trip) Kota Yogyakarta</h1>
    <p>Pemodelan Graf Berarah Berbobot pada Jaringan Jalan OpenStreetMap Menggunakan Algoritma Dijkstra &amp; Asymmetric TSP (Held-Karp DP) · Presentasi: Senin, 14 Desember 2026 (07.30–09.10 WIB)</p>
</div>

<div class="kpi-strip">
    <div class="kpi-box"><div class="kpi-val">{osm['lscc_nodes']:,}</div><div class="kpi-lbl">Simpul Jalan OSM (LSCC)<br>{osm['lscc_edges']:,} sisi ({osm['oneway_edges_lscc']:,} satu arah)</div></div>
    <div class="kpi-box amber"><div class="kpi-val">-{save_pct:.1f}%</div><div class="kpi-lbl">Hemat Jarak &amp; BBM (Sk. A)<br>{naive['dist_km']:.2f} → {opt_d['dist_km']:.2f} km (-{save_km:.2f} km)</div></div>
    <div class="kpi-box blue"><div class="kpi-val">-{save_time_b_pct:.1f}%</div><div class="kpi-lbl">Hemat Waktu (Skenario B)<br>{naive['time_min']:.1f} → {opt_t['time_min']:.1f} mnt (-{save_time_b:.1f} mnt)</div></div>
    <div class="kpi-box coral"><div class="kpi-val">35 / 45</div><div class="kpi-lbl">Pasangan Asimetris (&gt;50 m)<br>Terbesar Δ = 1,52 km (Malioboro)</div></div>
</div>

<h2>1. Sumber Database Publik &amp; Statistik Graf Jaringan Jalan</h2>
<div class="two-col">
    <div class="info-card">
        <h3>Link Database Publik (Wajib Kumpul Classroom)</h3>
        <ul>
            <li><b>Kaggle — Indonesia Tourism Destination (aprabowo):</b><br><span class="mono">https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination</span></li>
            <li><b>Mirror Raw CSV (tourism_with_id.csv):</b><br><span class="mono">https://raw.githubusercontent.com/halowisata/ViVe-Machine-Learning-Flask/HEAD/datasets/raw/tourism_with_id.csv</span></li>
            <li><b>OpenStreetMap &amp; Geofabrik Pulau Jawa:</b><br><span class="mono">https://www.openstreetmap.org/</span> · <span class="mono">https://download.geofabrik.de/asia/indonesia.html</span></li>
            <li><b>Overpass API:</b> <span class="mono">https://overpass.openstreetmap.fr/api/interpreter</span><br>Bounding Box: <span class="mono">(-7.836, 110.346, -7.746, 110.420)</span></li>
        </ul>
    </div>
    <div class="info-card">
        <h3>Statistik Graf OpenStreetMap &amp; Parameter Model</h3>
        <ul>
            <li><b>Total Ruas Jalan (Ways):</b> {osm['total_ways']:,} ruas ({osm['oneway_ways']:,} ruas satu arah)</li>
            <li><b>Graf Mentah:</b> |V| = {osm['raw_nodes']:,} simpul, |E| = {osm['raw_edges']:,} sisi</li>
            <li><b>Graf Aktif (LSCC):</b> |V| = {osm['lscc_nodes']:,} simpul, |E| = {osm['lscc_edges']:,} sisi berarah ({osm['oneway_edges_lscc']:,} satu arah)</li>
            <li><b>Kecepatan Kelas Jalan OSM:</b> trunk 48 · primary 38 · secondary 32 · tertiary 26 · unclassified 20 · residential 16 km/jam</li>
            <li><b>Asumsi Estimasi BBM:</b> 12 km/liter · Pertalite Rp 10.000/liter</li>
        </ul>
    </div>
</div>

<h2>2. Data 10 Destinasi Wisata Yogyakarta Terpilih (Kaggle: tourism_with_id.csv)</h2>
<table>
    <thead>
        <tr>
            <th class="c">Kode</th><th class="c">ID</th><th>Nama Destinasi Wisata</th><th>Kategori</th>
            <th class="c">Rating</th><th class="r">Tiket</th><th>Koordinat (Lat, Lon)</th><th class="r">Snap OSM</th><th class="c">Peran</th>
        </tr>
    </thead>
    <tbody>
        {"".join(dest_rows)}
    </tbody>
</table>

<!-- ==================== HALAMAN 2: MATRIKS DIJKSTRA & ASIMETRI ==================== -->
<div class="page-break"></div>
<h2>3. Matriks Jarak Asimetris 10×10 (km) Hasil Algoritma Dijkstra</h2>
<p>Setiap sel (i, j) merupakan jarak lintasan terpendek aktual mengikuti arah jalan OpenStreetMap dari destinasi baris <i>i</i> ke kolom <i>j</i> (100% terverifikasi identik dengan <span class="mono">nx.dijkstra_path_length</span>). Sel berwarna merah menandai 3 pasangan paling asimetris akibat jalan satu arah.</p>
{mat_dist_html}

<h2>4. Matriks Estimasi Waktu Tempuh 10×10 (menit) Hasil Algoritma Dijkstra</h2>
<p>Dihitung pada graf yang sama menggunakan bobot waktu tempuh (<span class="mono">time_s = distance_m / speed_ms</span>) sesuai hierarki kecepatan kelas jalan OpenStreetMap.</p>
{mat_time_html}

<h2>5. Top-10 Pasangan Paling Asimetris Akibat Jalan Satu Arah (35/45 Pasangan &gt;50 m)</h2>
<table>
    <thead>
        <tr>
            <th class="c">#</th><th>Simpul A</th><th>Simpul B</th>
            <th class="r">A → B</th><th class="r">B → A</th><th class="r">Selisih |Δ|</th><th class="r">Waktu A→B vs B→A</th>
        </tr>
    </thead>
    <tbody>
        {"".join(asym_rows)}
    </tbody>
</table>

<!-- ==================== HALAMAN 3: HASIL SKENARIO & SEGMEN ==================== -->
<div class="page-break"></div>
<h2>6. Perbandingan Lengkap 5 Strategi Optimasi &amp; Benchmark Algoritma (N=10)</h2>
<table class="cmp-tbl">
    <thead>
        <tr>
            <th style="width:22%;">Strategi / Skenario</th><th style="width:28%;">Urutan Simpul (Start &amp; Finish: V0)</th>
            <th class="r nw">Jarak</th><th class="r nw">Hemat</th>
            <th class="r nw">Waktu</th><th class="r nw">Hemat</th>
            <th class="r nw">Est. BBM</th><th class="r nw">Runtime</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="b">1. Urutan Naif (Rating)</td>
            <td class="mono">{" → ".join(naive["tour_codes"])}</td>
            <td class="r mono nw">{naive['dist_km']:.2f} km</td><td class="r mono nw">Baseline</td>
            <td class="r mono nw">{naive['time_min']:.1f} mnt</td><td class="r mono nw">Baseline</td>
            <td class="r mono nw">{naive['fuel_liter']:.2f} L<br>(Rp {naive['fuel_cost_idr']:,})</td><td class="r mono nw">—</td>
        </tr>
        <tr>
            <td class="b">2. TSP Nearest Neighbor O(n²)</td>
            <td class="mono">{" → ".join(nn["tour_codes"])}</td>
            <td class="r mono nw">{nn['dist_km']:.2f} km</td><td class="r mono nw">-{(1-nn['dist_km']/naive['dist_km'])*100:.1f}%</td>
            <td class="r mono nw">{nn['time_min']:.1f} mnt</td><td class="r mono nw">-{(1-nn['time_min']/naive['time_min'])*100:.1f}%</td>
            <td class="r mono nw">{nn['fuel_liter']:.2f} L<br>(Rp {nn['fuel_cost_idr']:,})</td><td class="r mono nw">{nn['runtime_ms']:.3f} ms</td>
        </tr>
        <tr class="row-optimal">
            <td>3. Held-Karp — Sk. A (BBM) ★</td>
            <td class="mono">{" → ".join(opt_d["tour_codes"])}</td>
            <td class="r mono nw">{opt_d['dist_km']:.2f} km</td><td class="r mono nw">-{save_pct:.1f}%</td>
            <td class="r mono nw">{opt_d['time_min']:.1f} mnt</td><td class="r mono nw">-{(1-opt_d['time_min']/naive['time_min'])*100:.1f}%</td>
            <td class="r mono nw">{opt_d['fuel_liter']:.2f} L<br>(Rp {opt_d['fuel_cost_idr']:,})</td><td class="r mono nw">{opt_d['runtime_ms']:.2f} ms</td>
        </tr>
        <tr>
            <td class="b">4. Kebalikan Arah (1-Arah)</td>
            <td class="mono">{" → ".join(rev["tour_codes"])}</td>
            <td class="r mono nw">{rev['dist_km']:.2f} km</td><td class="r mono nw">+{rev['extra_km']:.2f} km*</td>
            <td class="r mono nw">{rev['time_min']:.1f} mnt</td><td class="r mono nw">-{(1-rev['time_min']/naive['time_min'])*100:.1f}%</td>
            <td class="r mono nw">{rev['dist_km']/12:.2f} L</td><td class="r mono nw">—</td>
        </tr>
        <tr class="row-blue">
            <td>5. Held-Karp — Sk. B (Cepat) ★</td>
            <td class="mono">{" → ".join(opt_t["tour_codes"])}</td>
            <td class="r mono nw">{opt_t['dist_km']:.2f} km</td><td class="r mono nw">-{(1-opt_t['dist_km']/naive['dist_km'])*100:.1f}%</td>
            <td class="r mono nw">{opt_t['time_min']:.1f} mnt</td><td class="r mono nw">-{save_time_b_pct:.1f}%</td>
            <td class="r mono nw">{opt_t['fuel_liter']:.2f} L<br>(Rp {opt_t['fuel_cost_idr']:,})</td><td class="r mono nw">{opt_d['runtime_ms']:.2f} ms</td>
        </tr>
        <tr>
            <td class="b">6. Benchmark: Brute-Force</td>
            <td class="mono">{" → ".join(opt_d["tour_codes"])}</td>
            <td class="r mono nw">{opt_d['dist_km']:.2f} km</td><td class="r mono nw">Identik</td>
            <td class="r mono nw">{opt_d['time_min']:.1f} mnt</td><td class="r mono nw">Identik</td>
            <td class="r mono nw">{opt_d['fuel_liter']:.2f} L</td><td class="r mono nw">{opt_d['bruteforce_ms']:.1f} ms<br>({speedup:.0f}× lambat)</td>
        </tr>
    </tbody>
</table>
<p style="font-size:8pt;color:#475569;"><i>*Membalik urutan rute optimal menjadi searah jarum jam menambah penalti <b>+{rev['extra_km']:.2f} km</b> karena melawan arus satu arah Jl. Malioboro. Nearest Neighbor meleset <b>+8,0% (+3,04 km)</b> dari solusi optimal global.</i></p>

<h2>7. Rincian 10 Segmen Perjalanan Rute Optimal (Skenario A — Hemat BBM)</h2>
<table>
    <thead>
        <tr>
            <th class="c">Step</th><th>Destinasi Asal</th><th>Destinasi Tujuan</th>
            <th class="r">Jarak Segmen</th><th class="r">Waktu Segmen</th><th class="r">Akumulasi Jarak</th><th class="r">Akumulasi Waktu</th>
        </tr>
    </thead>
    <tbody>
        {"".join(seg_rows)}
    </tbody>
</table>

<h2>8. Perangkat Lunak &amp; Inti Algoritma Program</h2>
<div class="two-col algo-grid">
    <div class="info-card">
        <h3>Stack Perangkat Lunak</h3>
        <ul>
            <li><b>Python 3.11 + NetworkX:</b> Konstruksi <span class="mono">DiGraph</span> jalan OSM, ekstraksi LSCC, &amp; validasi silang Dijkstra (<span class="mono">assert &lt; 10⁻⁶</span>).</li>
            <li><b>NumPy, heapq, itertools:</b> Implementasi eksplisit Dijkstra Min-Heap <span class="mono">O((|V|+|E|) log |V|)</span> &amp; Held-Karp DP <span class="mono">O(n²·2ⁿ)</span>.</li>
            <li><b>Matplotlib:</b> Render 5 grafik &amp; peta resolusi 300 DPI.</li>
            <li><b>HTML5 + Three.js (WebGL):</b> Presentasi interaktif &amp; Diorama 3D Yogyakarta (10 landmark prosedural + mobil 3D).</li>
            <li><b>python-pptx + PowerPoint:</b> Slide akademik <span class="mono">.pptx</span> &amp; ekspor <span class="mono">.pdf</span> pengumpulan Classroom.</li>
        </ul>
    </div>
    <div class="code-box">def dijkstra_shortest_path(G, src, dst, w="distance_m"):
    dist, prev, pq, vis = {{src: 0.0}}, {{}}, [(0.0, src)], set()
    while pq:
        cur_d, u = heapq.heappop(pq)
        if u in vis: continue
        vis.add(u)
        if u == dst: break
        for v, d in G[u].items():
            nd = cur_d + d[w]
            if nd &lt; dist.get(v, float("inf")):
                dist[v], prev[v] = nd, u
                heapq.heappush(pq, (nd, v))
    return dist[dst], reconstruct_path(prev, dst)

# Held-Karp DP O(n^2 * 2^n):
# dp[(mask, j)] = min(dp[(mask ^ bit, k)] + W[k][j])</div>
</div>

<!-- ==================== HALAMAN 4-5: VISUALISASI UTAMA ==================== -->
<div class="page-break"></div>
<h2>9. Lampiran Visualisasi Analisis (300 DPI)</h2>
<div class="fig-box fig-2up">
    <img src="{figs['fig1']}" alt="Peta Jaringan Jalan OSM">
    <div class="fig-cap">Gambar 1. Graf berarah berbobot jaringan jalan OpenStreetMap Kota Yogyakarta (6.471 sisi satu arah oranye) &amp; 10 simpul destinasi.</div>
</div>
<div class="fig-box fig-2up">
    <img src="{figs['fig3']}" alt="Graf Abstrak TSP">
    <div class="fig-cap">Gambar 2. Pemodelan graf lengkap berarah G_wisata (10 simpul, 90 sisi) &amp; Sirkuit Hamilton Minimum 37,90 km hasil Held-Karp DP.</div>
</div>

<div class="page-break"></div>
<div class="fig-box fig-3up">
    <img src="{figs['fig4']}" alt="Perbandingan Peta Rute">
    <div class="fig-cap">Gambar 3. Perbandingan rute aktual di jalan Yogyakarta: Urutan Naif 52,96 km (kiri, bersilangan) vs Dijkstra + TSP 37,90 km (kanan, hemat 28,4%).</div>
</div>
<div class="fig-box fig-3up">
    <img src="{figs['fig5']}" alt="Evaluasi Skenario & Benchmark">
    <div class="fig-cap">Gambar 4. Evaluasi jarak/BBM, bukti dilema BBM vs Waktu Tempuh (Skenario B hemat 20,4 mnt), serta benchmark kompleksitas TSP (Held-Karp 138× lebih cepat).</div>
</div>
<div class="fig-box fig-3up">
    <img src="{figs['fig2']}" alt="Heatmap Matriks Jarak">
    <div class="fig-cap">Gambar 5. Heatmap matriks jarak asimetris 10×10 hasil Dijkstra beserta sorotan merah 3 pasangan paling asimetris di koridor Malioboro.</div>
</div>

<!-- ==================== HALAMAN 6: SKRIP PRESENTASI, KELEMAHAN & Q&A ==================== -->
<div class="page-break"></div>
<h2>10. Panduan Bicara Slide-per-Slide (Target 12 Menit · Rentang 10–15 Menit)</h2>
<table>
    <thead>
        <tr><th class="c" style="width:11%;">Slide</th><th class="c" style="width:10%;">Durasi</th><th style="width:26%;">Fokus Bahasan</th><th>Poin Kunci yang Disampaikan &amp; Aksi Demo</th></tr>
    </thead>
    <tbody>
        <tr><td class="c b">Slide 1</td><td class="c mono">0:30</td><td class="b">Sampul &amp; Identitas</td><td>Perkenalkan kelompok &amp; topik. <i>(Di versi HTML, boleh putar sebentar Tugu Pal Putih 3D untuk menarik perhatian!)</i></td></tr>
        <tr><td class="c b">Slide 2</td><td class="c mono">1:00</td><td class="b">Permasalahan (20%)</td><td>Jelaskan 3 masalah nyata: rute rating bolak-balik, dilema BBM vs waktu, &amp; jalan satu arah Malioboro–Keraton.</td></tr>
        <tr><td class="c b">Slide 3</td><td class="c mono">1:00</td><td class="b">Dataset Publik (15%)</td><td>Tekankan 100% data asli (bukan dummy): 10 POI Kaggle (V0 Tugu sebagai depot) + 46.565 simpul jalan OSM.</td></tr>
        <tr><td class="c b">Slide 4</td><td class="c mono">1:15</td><td class="b">Pemodelan Graf (25%)</td><td>Jelaskan graf dua lapis: Lapis 1 DiGraph OSM (LSCC + 6.471 sisi satu arah oranye), Lapis 2 Graf Lengkap Wisata 10×9 = 90 sisi.</td></tr>
        <tr><td class="c b">Slide 5</td><td class="c mono">1:15</td><td class="b">Dijkstra vs TSP</td><td>Bedakan tegas Dijkstra (titik-ke-titik) vs TSP (keliling semua titik). <i>Demo HTML: geser slider N=10 → N=15 (Brute-Force 87,1 miliar!).</i></td></tr>
        <tr><td class="c b">Slide 6</td><td class="c mono">0:45</td><td class="b">Software &amp; Validasi</td><td>Tunjukkan pipeline Python (NetworkX, NumPy, Matplotlib) &amp; validasi ganda: Dijkstra = NetworkX (100%), Held-Karp = Brute-Force.</td></tr>
        <tr><td class="c b">Slide 7</td><td class="c mono">1:15</td><td class="b">Matriks Asimetris</td><td>Soroti 35/45 pasang asimetris. <i>Demo HTML: klik kotak merah Malioboro↔Taman Sari (2,48 vs 4,00 km, Δ=1,52 km).</i></td></tr>
        <tr><td class="c b">Slide 8</td><td class="c mono">2:00</td><td class="b">Demo Simulator 3D/TSP</td><td><i>Demo HTML: putar animasi Diorama 3D Yogyakarta!</i> Bandingkan Naif (52,96 km) vs TSP BBM (37,90 km) vs Tercepat (78,6 mnt) vs Arah Balik (+1,04 km).</td></tr>
        <tr><td class="c b">Slide 9–10</td><td class="c mono">1:30</td><td class="b">Hasil &amp; Trade-Off</td><td>Tunjukkan penghematan -28,4% BBM (Skenario A) &amp; dilema waktu: +1,91 km lewat arteri/Ring Road menghemat 20,4 menit (Skenario B, -36,2% vs Naif).</td></tr>
        <tr><td class="c b">Slide 11–12</td><td class="c mono">1:30</td><td class="b">Makna, Batasan &amp; Tutup</td><td>Rekomendasi praktis wisatawan/travel + akui 4 keterbatasan secara jujur + biarkan slide Kesimpulan &amp; Referensi tampil saat Q&amp;A.</td></tr>
    </tbody>
</table>

<h2>11. Kelemahan Analisis &amp; Contekan Jawaban Q&amp;A Dosen</h2>
<div class="qa-card">
    <div class="qa-q">Q1: Mengapa tidak cukup pakai Algoritma Dijkstra saja, kenapa harus ditambah TSP?</div>
    <div class="qa-a"><b>Jawab:</b> Secara teori graf, Dijkstra hanya mencari lintasan terpendek antara dua simpul (<i>single-source shortest path</i>). Mengunjungi seluruh 10 destinasi tepat sekali lalu kembali ke titik asal adalah masalah <b>Sirkuit Hamilton Berbobot Minimum (Asymmetric TSP)</b>. Jadi keduanya saling melengkapi: Dijkstra menyusun matriks jarak jalan asli 10×10, lalu Held-Karp TSP mencari urutan keliling optimalnya.</div>
</div>
<div class="qa-card">
    <div class="qa-q">Q2: Kenapa graf jalan OSM diambil LSCC (Largest Strongly Connected Component)?</div>
    <div class="qa-a"><b>Jawab:</b> Pada data mentah OSM (48.418 simpul), ada beberapa gang buntu atau potongan ruas di tepi batas peta yang tidak punya jalan keluar (tidak terhubung kuat). Dengan mengambil <b>LSCC</b> (46.565 simpul), kita menjamin secara matematis setiap pasangan destinasi (i, j) memiliki lintasan berarah yang sah dan tidak menghasilkan jarak tak hingga (∞).</div>
</div>
<div class="qa-card">
    <div class="qa-q">Q3: Kenapa tidak mempertimbangkan macet real-time, lampu merah, atau jam buka Keraton (tutup 14.00 WIB)?</div>
    <div class="qa-a"><b>Jawab:</b> Betul Pak/Bu, itu memang keterbatasan utama model statis kami (kecepatan tetap 16–48 km/jam per kelas jalan OSM, tanpa <i>turn restrictions</i> dan tanpa <i>time windows</i>). Fokus studi ini adalah membuktikan pengaruh struktur graf berarah satu arah dan dilema jarak vs waktu. Untuk pengembangan lanjutan ke aplikasi lapangan, model dapat diperluas menjadi <b>Time-Dependent Dijkstra</b> (API lalu lintas live) dan <b>TSP with Time Windows (TSPTW)</b>.</div>
</div>
<div class="qa-card">
    <div class="qa-q">Q4: Bagaimana jika jumlah destinasinya 50 titik? Apakah Held-Karp masih kuat?</div>
    <div class="qa-a"><b>Jawab:</b> Tidak, karena kompleksitas Held-Karp adalah O(n²·2ⁿ) (memori O(n·2ⁿ)), ideal hingga sekitar N ≤ 18–20. Untuk N = 10 sangat instan (3,14 ms, 138× lebih cepat dari Brute-Force). Jika N mencapai 50 titik, tahap Dijkstra tetap sama, tetapi tahap TSP harus diganti ke heuristik/metaheuristik seperti <b>Nearest Neighbor + 2-Opt</b>, <b>Simulated Annealing</b>, atau <b>Genetic Algorithm</b>.</div>
</div>
<div class="qa-card">
    <div class="qa-q">Q5: Kenapa ada jarak snapping hingga 152 meter (mis. Gembira Loka &amp; Taman Sari), dan apa efek batas peta?</div>
    <div class="qa-a"><b>Jawab:</b> Koordinat di dataset Kaggle umumnya menunjuk ke titik tengah kawasan/bangunan wisata, sedangkan simpul graf berada pada ruas jalan terdekat di luar area (gerbang/parkir), sehingga wajar terjadi jarak <i>snapping</i> 9,5–152,4 m. Selain itu, pemotongan <i>bounding box</i> membuat rute memutar jauh di luar batas kotak kota tidak ikut terhitung, dan estimasi BBM masih linear 12 km/L tanpa faktor <i>stop-and-go</i>.</div>
</div>

</body>
</html>"""
    return html


def main():
    html_path = os.path.join(OUTPUT_DIR, "_panduan_temp.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(build_handbook_html())
    print(f"HTML READY -> {html_path} ({os.path.getsize(html_path)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
