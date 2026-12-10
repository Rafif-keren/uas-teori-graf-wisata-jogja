"""
Generator Presentasi HTML Interaktif & Beranimasi (Zero-Dependency Single File)
Mengikuti standar frontend-slides (Fixed 1920x1080 Stage, viewport-base.css,
staggered reveals, inline edit mode, + 3 modul interaktif berbasis data nyata):
  1. Interactive Big-O Complexity Explorer (Slide 5)
  2. Interactive Asymmetric Dijkstra Matrix 10x10 Inspector (Slide 7)
  3. Live Animated OpenStreetMap Yogyakarta Route Simulator (Slide 8)

Output: output/Presentasi_Interaktif_Wisata_Jogja.html
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

GROUP_INFO = {
    "kelompok": "Tim Penyusun",
    "kelas": "TI J 2025 · Semester 3",
    "matkul": "Teori Graf dan Aplikasinya (TIN 6227)",
    "institusi": "Teknologi Informasi · Universitas Negeri Yogyakarta",
    "tanggal": "14 Desember 2026",
    "anggota": [
        ("Labib Nur Hidayat", "25051130044"),
        ("Roihan Anwar", "25051130047"),
        ("Rafif Athallah Pratama", "25051130055"),
        ("Hanu Hermawan", "25051130083"),
    ],
}

SPEAKER_NOTES = [
    "Slide 1 (0:30): Selamat pagi Bapak/Ibu Dosen dan teman-teman TI J 2025. Kami mempresentasikan Final Project UAS Teori Graf: Optimasi Rute Wisata Sehari Kota Yogyakarta menggunakan Dijkstra dan TSP pada jaringan jalan nyata OpenStreetMap.",
    "Slide 2 (1:00): Wisatawan sering menyusun rute dari rating tertinggi sehingga bolak-balik. Di Yogyakarta ada dua tantangan nyata: dilema BBM vs waktu tempuh dan banyaknya jalan satu arah di pusat kota (Malioboro–Keraton).",
    "Slide 3 (1:00): Data 100% publik & nyata — 10 destinasi ikonik dari Kaggle Indonesia Tourism Destination (V0 Tugu Pal Putih sebagai Start/Finish) dan 46.565 simpul jalan nyata OpenStreetMap Kota Yogyakarta.",
    "Slide 4 (1:15): Pemodelan graf dilakukan dua lapis: Lapis 1 berupa DiGraph jalan OSM (LSCC agar semua titik saling terjangkau, mempertahankan 6.471 sisi satu arah), Lapis 2 berupa graf wisata lengkap berarah 10 simpul (90 sisi asimetris).",
    "Slide 5 (1:15): Tegaskan perbedaan Dijkstra (shortest path 2 titik) dan TSP (Sirkuit Hamilton minimum). Coba geser slider N pada slide ini untuk menunjukkan bagaimana Brute-Force (n-1)! meledak dibanding Held-Karp O(n²·2ⁿ)!",
    "Slide 6 (0:45): Seluruh kode ditulis dalam Python (NetworkX, NumPy, Matplotlib). Dijkstra custom Min-Heap divalidasi 100% identik dengan NetworkX, dan Held-Karp divalidasi identik dengan Brute-Force.",
    "Slide 7 (1:15): Klik salah satu kotak merah pada matriks interaktif ini! 35 dari 45 pasangan bersifat asimetris (>50 m). Malioboro → Taman Sari hanya 2,48 km, tapi pulangnya 4,00 km (selisih 1,52 km) karena jalan satu arah!",
    "Slide 8 (2:00): DEMO LIVE! Klik tombol Play untuk memutar animasi rute di peta jalan asli Yogyakarta. Bandingkan Urutan Naif (merah, kusut 52,96 km) dengan TSP Hemat BBM (teal, 37,90 km) dan TSP Tercepat (biru, 78,6 mnt lewat Ring Road) serta Kebalikan Arah (+1,04 km penalti 1-arah)!",
    "Slide 9 (0:45): Perbandingan statis berdampingan pada peta jalan OSM: dari rute naif bersilangan 52,96 km menjadi putaran melingkar 37,90 km — hemat 15,07 km atau 28,4% jarak & BBM.",
    "Slide 10 (1:00): Bukti kuantitatif dilema BBM vs Waktu: Skenario B menambah 1,91 km (+5%) karena lewat jalan arteri/Ring Road, tetapi menghemat 20,4 menit (-20,6% dibanding Skenario A dan -36,2% dibanding rute naif).",
    "Slide 11 (1:00): Makna praktis bagi wisatawan & agen travel sekaligus keterbatasan jujur: kecepatan masih statis per kelas jalan OSM dan belum memasukkan jam buka (time windows) — peluang pengembangan ke TSPTW.",
    "Slide 12 (0:45): Biarkan slide Kesimpulan & Sumber Dataset ini tampil selama sesi tanya jawab. Terima kasih, kami siap menerima pertanyaan!",
]


def build_html():
    with open(os.path.join(OUTPUT_DIR, "hasil_analisis.json"), encoding="utf-8") as f:
        analysis = json.load(f)
    with open(os.path.join(OUTPUT_DIR, "rute_web_data.json"), encoding="utf-8") as f:
        web_data = json.load(f)

    osm = analysis["osm_stats"]
    dests = analysis["destinations"]
    res = analysis["results"]
    naive = res["naive_rating"]
    nn = res["nn_distance"]
    opt_d = res["tsp_exact_distance"]
    opt_t = res["tsp_exact_time"]
    rev = res["tsp_reverse_direction"]
    save_km = naive["dist_km"] - opt_d["dist_km"]
    save_pct = (1.0 - opt_d["dist_km"] / naive["dist_km"]) * 100.0
    save_time_b_pct = (1.0 - opt_t["time_min"] / naive["time_min"]) * 100.0
    speedup = opt_d["bruteforce_ms"] / opt_d["runtime_ms"]

    # Baris tabel 10 destinasi (Slide 3)
    dest_rows_html = []
    for idx, d in enumerate(dests):
        is_start = idx == 0
        row_cls = "row-depot" if is_start else ""
        role_badge = '<span class="pill pill-coral">Start / Finish</span>' if is_start else f'<span class="pill pill-slate">Snap {d["snap_dist_m"]} m</span>'
        dest_rows_html.append(
            f'<tr class="{row_cls}">'
            f'<td class="mono bold">{d["code"]}</td>'
            f'<td class="mono">{d["place_id"]}</td>'
            f'<td class="bold">{d["name"]}</td>'
            f'<td>{d["category"]}</td>'
            f'<td class="mono bold rating-cell">★ {d["rating"]:.1f}</td>'
            f'<td class="mono">{d["lat"]:.5f}, {d["lon"]:.5f}</td>'
            f'<td>{role_badge}</td>'
            f'</tr>'
        )
    dest_table_body = "\n".join(dest_rows_html)

    # Kartu anggota di Cover (Slide 1)
    members_html = "\n".join(
        f'''<div class="member-card reveal" style="transition-delay:{0.28 + i*0.08:.2f}s">
              <div class="member-name" data-editable="true">{nama}</div>
              <div class="member-nim mono" data-editable="true">{nim}</div>
            </div>'''
        for i, (nama, nim) in enumerate(GROUP_INFO["anggota"])
    )

    embedded_json = json.dumps(web_data, separators=(",", ":"), ensure_ascii=False)
    notes_json = json.dumps(SPEAKER_NOTES, ensure_ascii=False)
    top_asym_json = json.dumps(analysis["top_asymmetric_pairs"][:3], ensure_ascii=False)

    html = f'''<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Optimasi Rute Wisata Sehari Kota Yogyakarta — Dijkstra + TSP</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700;9..144,800&family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<script type="importmap">
{{
  "imports": {{
    "three": "https://cdn.jsdelivr.net/npm/three@0.186.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.186.0/examples/jsm/"
  }}
}}
</script>
<style>
/* ===========================================
   CSS CUSTOM PROPERTIES — CARTOGRAPHIC EDITORIAL
   Ubah variabel di bawah untuk mengganti tema warna & font
   =========================================== */
:root {{
    --stage-bg: #070d18;
    --slide-bg: #faf8f3;
    --dark-bg: #0e192c;
    --dark-panel: #152540;
    --ink: #132038;
    --ink-soft: #475569;
    --muted: #64748b;
    --border: #dfd9cc;
    --border-dark: rgba(255, 255, 255, 0.12);
    --teal: #0f766e;
    --teal-bright: #14b8a6;
    --teal-soft: #e6f6f4;
    --amber: #c26d2d;
    --gold: #f59e0b;
    --amber-soft: #fef3c7;
    --coral: #dc2626;
    --coral-soft: #fee2e2;
    --blue: #2563eb;
    --blue-soft: #dbeafe;
    --white: #ffffff;

    --font-display: 'Fraunces', Georgia, serif;
    --font-body: 'Plus Jakarta Sans', sans-serif;
    --font-mono: 'JetBrains Mono', monospace;

    --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
    --duration-normal: 0.65s;
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

/* ===========================================
   FIXED 16:9 STAGE: MANDATORY BASE STYLES (viewport-base.css)
   =========================================== */
html,
body {{
    width: 100%;
    height: 100%;
    margin: 0;
    overflow: hidden;
    background: var(--stage-bg, #000);
    font-family: var(--font-body);
    color: var(--ink);
    -webkit-font-smoothing: antialiased;
}}

.deck-viewport {{
    position: fixed;
    inset: 0;
    overflow: hidden;
    background: var(--stage-bg, #000);
}}

.deck-stage {{
    position: absolute;
    left: 0;
    top: 0;
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    transform-origin: 0 0;
    background: var(--slide-bg, #fff);
    box-shadow: 0 30px 90px rgba(0, 0, 0, 0.65);
}}

.slide {{
    position: absolute;
    inset: 0;
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    display: block;
    visibility: hidden;
    opacity: 0;
    pointer-events: none;
    background: var(--slide-bg, #fff);
    transition: opacity 0.45s var(--ease-out-expo);
}}

.slide.active,
.slide.visible {{
    visibility: visible;
    opacity: 1;
    pointer-events: auto;
    z-index: 1;
}}

img, video, canvas, svg {{
    max-width: 100%;
    max-height: 100%;
}}

.deck-controls {{
    position: fixed;
    left: 50%;
    bottom: 10px;
    transform: translateX(-50%);
    max-width: calc(100vw - 16px);
    z-index: 1000;
}}

@media print {{
    html, body {{ width: 1920px; height: auto; overflow: visible; background: #fff; }}
    .deck-viewport {{ position: static; overflow: visible; background: #fff; }}
    .deck-stage {{ position: static; width: auto; height: auto; transform: none !important; background: none; box-shadow: none; }}
    .slide {{
        position: relative; display: block !important; visibility: visible !important;
        opacity: 1 !important; pointer-events: auto !important;
        width: 1920px; height: 1080px; break-after: page; page-break-after: always;
    }}
    .slide:last-child {{ break-after: auto; page-break-after: auto; }}
    .deck-controls, .edit-hotzone, .edit-toggle, .notes-drawer, .overview-modal, .toast {{ display: none !important; }}
}}

@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
        animation-duration: 0.01ms !important;
        transition-duration: 0.2s !important;
    }}
}}

/* ===========================================
   ANIMATIONS & STAGGERED REVEALS
   =========================================== */
.reveal {{
    opacity: 0;
    transform: translateY(28px);
    transition: opacity var(--duration-normal) var(--ease-out-expo),
                transform var(--duration-normal) var(--ease-out-expo);
}}
.reveal-scale {{
    opacity: 0;
    transform: scale(0.95);
    transition: opacity 0.7s var(--ease-out-expo),
                transform 0.7s var(--ease-out-expo);
}}
.slide.visible .reveal,
.slide.visible .reveal-scale {{
    opacity: 1;
    transform: translateY(0) scale(1);
}}
.d1 {{ transition-delay: 0.08s; }}
.d2 {{ transition-delay: 0.16s; }}
.d3 {{ transition-delay: 0.24s; }}
.d4 {{ transition-delay: 0.32s; }}
.d5 {{ transition-delay: 0.40s; }}

@keyframes dashFlow {{
    to {{ stroke-dashoffset: -120; }}
}}
@keyframes pulseRing {{
    0% {{ transform: scale(1); opacity: 0.75; }}
    100% {{ transform: scale(2.4); opacity: 0; }}
}}

/* ===========================================
   SHARED SLIDE FRAME & TYPOGRAPHY (1920x1080)
   =========================================== */
.slide-inner {{
    width: 1920px;
    height: 1080px;
    padding: 48px 80px 118px 80px;
    display: flex;
    flex-direction: column;
    position: relative;
}}
.slide.dark-theme {{
    background: radial-gradient(ellipse at 15% 15%, rgba(20, 184, 166, 0.14), transparent 50%),
                radial-gradient(ellipse at 88% 85%, rgba(245, 158, 11, 0.12), transparent 50%),
                var(--dark-bg);
    color: var(--white);
}}
.slide.light-theme {{
    background: radial-gradient(circle at 92% 8%, rgba(15, 118, 110, 0.05), transparent 36%),
                var(--slide-bg);
}}
.grid-overlay {{
    position: absolute;
    inset: 0;
    background-image:
        linear-gradient(rgba(19, 32, 56, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(19, 32, 56, 0.03) 1px, transparent 1px);
    background-size: 64px 64px;
    pointer-events: none;
}}
.dark-theme .grid-overlay {{
    background-image:
        linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px);
}}

.slide-header {{
    margin-bottom: 22px;
    position: relative;
    z-index: 2;
}}
.kicker {{
    font-family: var(--font-mono);
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--teal);
    margin-bottom: 10px;
    display: inline-flex;
    align-items: center;
    gap: 10px;
}}
.dark-theme .kicker {{ color: var(--teal-bright); }}
.slide-title {{
    font-family: var(--font-display);
    font-size: 46px;
    font-weight: 700;
    line-height: 1.14;
    color: var(--ink);
    letter-spacing: -0.02em;
}}
.dark-theme .slide-title {{ color: var(--white); }}

.slide-footer {{
    position: absolute;
    left: 80px;
    right: 80px;
    bottom: 82px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 15px;
    color: var(--muted);
    z-index: 2;
}}
.dark-theme .slide-footer {{ color: rgba(226, 232, 240, 0.55); }}
.slide-num {{
    font-family: var(--font-mono);
    font-weight: 700;
    color: var(--ink);
}}
.dark-theme .slide-num {{ color: var(--teal-bright); }}

.mono {{ font-family: var(--font-mono); }}
.bold {{ font-weight: 700; }}

.card {{
    background: var(--white);
    border: 1.5px solid var(--border);
    border-radius: 20px;
    padding: 28px 32px;
    box-shadow: 0 8px 24px rgba(19, 32, 56, 0.04);
    transition: transform 0.3s var(--ease-out-expo), box-shadow 0.3s ease;
}}
.card-hover:hover {{
    transform: translateY(-4px);
    box-shadow: 0 16px 36px rgba(19, 32, 56, 0.09);
}}
.card-dark {{
    background: rgba(21, 37, 64, 0.85);
    border: 1.5px solid var(--border-dark);
    border-radius: 20px;
    padding: 28px 32px;
}}
.pill {{
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 700;
    font-family: var(--font-mono);
}}
.pill-teal {{ background: var(--teal-soft); color: var(--teal); }}
.pill-coral {{ background: var(--coral-soft); color: var(--coral); }}
.pill-amber {{ background: var(--amber-soft); color: var(--amber); }}
.pill-slate {{ background: #f1f5f9; color: var(--ink-soft); }}

/* ===========================================
   SLIDE 1: HERO COVER
   =========================================== */
.cover-layout {{
    display: grid;
    grid-template-columns: 1.32fr 0.68fr;
    gap: 56px;
    height: 100%;
    align-items: stretch;
    position: relative;
    z-index: 2;
}}
.cover-left {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 16px 0;
}}
.cover-badge {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: rgba(20, 184, 166, 0.16);
    border: 1px solid rgba(20, 184, 166, 0.45);
    color: #5eead4;
    padding: 10px 20px;
    border-radius: 999px;
    font-family: var(--font-mono);
    font-size: 16px;
    font-weight: 600;
    width: fit-content;
}}
.cover-title {{
    font-family: var(--font-display);
    font-size: 76px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: -0.025em;
    color: var(--white);
    margin: 26px 0 22px;
}}
.cover-title span {{ color: #5eead4; }}
.cover-sub {{
    font-size: 24px;
    line-height: 1.48;
    color: #cbd5e1;
    max-width: 960px;
}}
.cover-kpis {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 22px;
    margin-top: 34px;
}}
.cover-kpi {{
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 22px 24px;
}}
.cover-kpi-val {{
    font-family: var(--font-display);
    font-size: 46px;
    font-weight: 800;
    color: var(--gold);
    line-height: 1.05;
}}
.cover-kpi-val.teal {{ color: #5eead4; }}
.cover-kpi-lbl {{
    font-size: 16px;
    color: #cbd5e1;
    margin-top: 8px;
    font-weight: 500;
}}
.cover-meta {{
    font-size: 17px;
    color: #94a3b8;
    margin-top: 28px;
}}
.cover-right {{
    background: rgba(15, 28, 50, 0.88);
    border: 1.5px solid rgba(255, 255, 255, 0.12);
    border-radius: 26px;
    padding: 36px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    backdrop-filter: blur(8px);
}}
.group-tag {{
    font-family: var(--font-display);
    font-size: 32px;
    font-weight: 700;
    color: var(--gold);
}}
.group-sub {{
    font-family: var(--font-mono);
    font-size: 14px;
    letter-spacing: 0.12em;
    color: #94a3b8;
    margin-top: 6px;
    margin-bottom: 22px;
}}
.members-list {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
}}
.member-card {{
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 14px;
    padding: 13px 16px;
}}
.member-name {{
    font-size: 18px;
    font-weight: 700;
    color: var(--white);
}}
.member-nim {{
    font-size: 14px;
    color: #5eead4;
    margin-top: 3px;
}}
.tugu3d-stage {{
    position: relative;
    width: 100%;
    height: 310px;
    border-radius: 18px;
    background: radial-gradient(circle at 50% 42%, rgba(20, 184, 166, 0.16), rgba(7, 13, 24, 0.92) 72%);
    border: 1px solid rgba(255, 255, 255, 0.12);
    overflow: hidden;
    margin-bottom: 18px;
    cursor: grab;
}}
.tugu3d-stage:active {{ cursor: grabbing; }}
.tugu3d-stage canvas {{ width: 100%; height: 100%; display: block; }}
.tugu3d-caption {{
    position: absolute;
    left: 14px;
    right: 14px;
    bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: var(--font-mono);
    font-size: 12px;
    color: #94a3b8;
    pointer-events: none;
}}
.tugu3d-caption span {{
    background: rgba(7, 13, 24, 0.78);
    padding: 3px 9px;
    border-radius: 7px;
    border: 1px solid rgba(255, 255, 255, 0.08);
}}
.tugu3d-caption span.accent {{ color: #fbbf24; font-weight: 700; }}
.cover-hint {{
    margin-top: 18px;
    padding-top: 16px;
    border-top: 1px solid rgba(255, 255, 255, 0.10);
    font-size: 14px;
    color: #94a3b8;
    font-family: var(--font-mono);
}}
.cover-bg-svg {{
    position: absolute;
    inset: 0;
    opacity: 0.22;
    pointer-events: none;
    z-index: 1;
}}
.cover-flow-path {{
    stroke-dasharray: 18 12;
    animation: dashFlow 4s linear infinite;
}}

/* ===========================================
   SLIDE 2: PERMASALAHAN & TUJUAN
   =========================================== */
.two-col-60-40 {{
    display: grid;
    grid-template-columns: 1.42fr 0.98fr;
    gap: 36px;
    flex: 1;
    min-height: 0;
}}
.stack-3 {{
    display: flex;
    flex-direction: column;
    gap: 22px;
    justify-content: space-between;
}}
.prob-card {{
    flex: 1;
    display: flex;
    gap: 22px;
    align-items: flex-start;
    padding: 26px 30px;
}}
.prob-num {{
    width: 54px;
    height: 54px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: var(--font-display);
    font-size: 26px;
    font-weight: 800;
    flex-shrink: 0;
}}
.prob-title {{
    font-size: 23px;
    font-weight: 700;
    color: var(--ink);
    margin-bottom: 8px;
}}
.prob-desc {{
    font-size: 19px;
    line-height: 1.48;
    color: var(--ink-soft);
}}
.goal-panel {{
    background: var(--dark-bg);
    color: var(--white);
    border-radius: 24px;
    padding: 38px 38px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}
.goal-item {{
    display: flex;
    gap: 16px;
    align-items: flex-start;
    padding: 16px 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}}
.goal-item:last-child {{ border-bottom: none; }}
.goal-idx {{
    font-family: var(--font-mono);
    font-size: 16px;
    font-weight: 700;
    color: var(--gold);
    padding-top: 3px;
}}
.goal-txt {{
    font-size: 19.5px;
    line-height: 1.45;
    color: #e2e8f0;
}}
.goal-txt strong {{ color: #5eead4; }}

/* ===========================================
   SLIDE 3: SUMBER DATA & TABEL 10 DESTINASI
   =========================================== */
.source-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 22px;
    margin-bottom: 14px;
}}
.source-card {{
    padding: 14px 22px;
    border-radius: 16px;
    background: var(--white);
    border: 1.5px solid var(--border);
}}
.source-card h3 {{ font-size: 19px; margin-bottom: 4px; }}
.source-card p {{ font-size: 15.5px; line-height: 1.38; color: var(--ink-soft); }}
.data-table-wrap {{
    flex: 1;
    min-height: 0;
    background: var(--white);
    border: 1.5px solid var(--border);
    border-radius: 18px;
    overflow: hidden;
}}
table.data-table {{
    width: 100%;
    height: 100%;
    border-collapse: collapse;
    font-size: 15.5px;
}}
table.data-table th {{
    background: var(--ink);
    color: var(--white);
    text-align: left;
    padding: 10px 16px;
    font-weight: 700;
    font-size: 15px;
}}
table.data-table td {{
    padding: 7px 16px;
    border-bottom: 1px solid #ece8df;
    color: var(--ink);
}}
table.data-table tbody tr:hover {{ background: var(--teal-soft); }}
table.data-table tr.row-depot {{ background: #fff5f5; }}
.rating-cell {{ color: var(--amber); }}

/* ===========================================
   SLIDE 4: PEMODELAN GRAF DUA LAPIS
   =========================================== */
.model-grid {{
    display: grid;
    grid-template-columns: 0.92fr 1.08fr;
    gap: 32px;
    flex: 1;
    min-height: 0;
}}
.layer-stack {{
    display: flex;
    flex-direction: column;
    gap: 24px;
}}
.layer-card {{
    flex: 1;
    padding: 26px 30px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.layer-card h3 {{
    font-size: 23px;
    font-weight: 800;
    margin-bottom: 14px;
}}
.clean-list {{
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 11px;
}}
.clean-list li {{
    font-size: 18px;
    line-height: 1.42;
    color: var(--ink-soft);
    padding-left: 22px;
    position: relative;
}}
.clean-list li::before {{
    content: "▸";
    position: absolute;
    left: 0;
    color: var(--teal);
    font-weight: 800;
}}
.clean-list li strong {{ color: var(--ink); }}
.fig-frame {{
    background: var(--white);
    border: 1.5px solid var(--border);
    border-radius: 22px;
    padding: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}}
.fig-frame img {{
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
    border-radius: 12px;
}}

/* ===========================================
   SLIDE 5: KONSEP + INTERACTIVE COMPLEXITY EXPLORER
   =========================================== */
.algo-top {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 26px;
    margin-bottom: 24px;
}}
.algo-box {{
    padding: 24px 28px;
}}
.algo-box h3 {{ font-size: 22px; margin-bottom: 10px; }}
.complexity-lab {{
    flex: 1;
    background: var(--dark-bg);
    color: var(--white);
    border-radius: 24px;
    padding: 28px 36px;
    display: grid;
    grid-template-columns: 0.92fr 1.08fr;
    gap: 36px;
    align-items: center;
}}
.slider-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 12px;
}}
.n-badge {{
    font-family: var(--font-display);
    font-size: 48px;
    font-weight: 800;
    color: var(--gold);
}}
input[type="range"].n-slider {{
    width: 100%;
    height: 10px;
    accent-color: #14b8a6;
    cursor: pointer;
    margin: 10px 0 18px;
}}
.verdict-box {{
    background: rgba(20, 184, 166, 0.14);
    border: 1px solid rgba(20, 184, 166, 0.4);
    border-radius: 14px;
    padding: 16px 20px;
    font-size: 17px;
    line-height: 1.45;
    color: #e2e8f0;
}}
.bar-row {{
    margin-bottom: 18px;
}}
.bar-row:last-child {{ margin-bottom: 0; }}
.bar-meta {{
    display: flex;
    justify-content: space-between;
    font-size: 16.5px;
    margin-bottom: 7px;
}}
.bar-track {{
    height: 22px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    overflow: hidden;
}}
.bar-fill {{
    height: 100%;
    border-radius: 999px;
    transition: width 0.35s var(--ease-out-expo);
}}

/* ===========================================
   SLIDE 6: PIPELINE & KODE PYTHON
   =========================================== */
.flow-5 {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 18px;
    margin-bottom: 26px;
}}
.flow-step {{
    background: var(--white);
    border: 1.5px solid var(--border);
    border-radius: 18px;
    padding: 18px 20px;
}}
.flow-step.highlight {{
    border-color: var(--teal);
    background: #f0fdfa;
}}
.flow-num {{
    font-family: var(--font-mono);
    font-size: 14px;
    font-weight: 700;
    color: var(--teal);
    margin-bottom: 6px;
}}
.flow-title {{ font-size: 18.5px; font-weight: 800; color: var(--ink); margin-bottom: 6px; }}
.flow-desc {{ font-size: 15px; line-height: 1.4; color: var(--ink-soft); }}
.code-layout {{
    display: grid;
    grid-template-columns: 1.35fr 0.65fr;
    gap: 28px;
    flex: 1;
    min-height: 0;
}}
.code-card {{
    background: #0d1626;
    color: #e2e8f0;
    border-radius: 22px;
    padding: 26px 30px;
    font-family: var(--font-mono);
    font-size: 15.5px;
    line-height: 1.58;
    overflow: hidden;
    display: flex;
    flex-direction: column;
}}
.code-head {{
    display: flex;
    justify-content: space-between;
    color: #94a3b8;
    font-size: 14px;
    padding-bottom: 14px;
    margin-bottom: 14px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}}
.code-card pre {{ white-space: pre-wrap; font-family: inherit; }}
.kw {{ color: #c084fc; }}
.fn {{ color: #38bdf8; }}
.str {{ color: #4ade80; }}
.cm {{ color: #64748b; }}

/* ===========================================
   SLIDE 7: INTERACTIVE ASYMMETRIC MATRIX 10x10
   =========================================== */
.matrix-layout {{
    display: grid;
    grid-template-columns: 1.28fr 0.72fr;
    gap: 32px;
    flex: 1;
    min-height: 0;
}}
.matrix-card {{
    background: var(--white);
    border: 1.5px solid var(--border);
    border-radius: 22px;
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
table.dmat {{
    width: 100%;
    border-collapse: separate;
    border-spacing: 4px;
    font-family: var(--font-mono);
    font-size: 14.5px;
}}
table.dmat th {{
    font-size: 14px;
    font-weight: 700;
    color: var(--ink);
    padding: 6px 4px;
    text-align: center;
}}
table.dmat th.row-hdr {{
    text-align: left;
    padding-right: 10px;
    font-family: var(--font-body);
    font-size: 14.5px;
    white-space: nowrap;
}}
table.dmat td {{
    text-align: center;
    padding: 9px 4px;
    border-radius: 8px;
    cursor: pointer;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    font-weight: 600;
}}
table.dmat td:hover {{
    transform: scale(1.08);
    z-index: 3;
    position: relative;
}}
table.dmat td.cell-asym {{
    box-shadow: inset 0 0 0 2.5px var(--coral);
}}
table.dmat td.cell-active {{
    box-shadow: 0 0 0 3px var(--ink), inset 0 0 0 2px #fff;
    transform: scale(1.08);
}}
table.dmat td.cell-mirror {{
    box-shadow: 0 0 0 3px var(--gold), inset 0 0 0 2px #fff;
    transform: scale(1.08);
}}
.inspector-panel {{
    display: flex;
    flex-direction: column;
    gap: 12px;
    min-height: 0;
}}
.inspect-card {{
    background: var(--dark-bg);
    color: var(--white);
    border-radius: 20px;
    padding: 20px 24px;
    flex: 1;
    min-height: 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}
.inspect-pair {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin: 12px 0;
}}
.dir-box {{
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    padding: 12px 14px;
}}
.dir-box .lbl {{ font-size: 13.5px; color: #94a3b8; font-family: var(--font-mono); }}
.dir-box .val {{ font-family: var(--font-display); font-size: 32px; font-weight: 800; margin-top: 4px; }}
.preset-btns {{
    display: flex;
    flex-direction: column;
    gap: 8px;
}}
.preset-btn {{
    background: var(--white);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 9px 14px;
    text-align: left;
    font-family: var(--font-body);
    font-size: 14px;
    font-weight: 600;
    color: var(--ink);
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: all 0.2s ease;
}}
.preset-btn:hover, .preset-btn.active {{
    border-color: var(--coral);
    background: #fff5f5;
    color: var(--coral);
}}

/* ===========================================
   SLIDE 8: LIVE INTERACTIVE YOGYAKARTA ROUTE SIMULATOR
   =========================================== */
.sim-layout {{
    display: grid;
    grid-template-columns: 1.18fr 0.82fr;
    gap: 30px;
    flex: 1;
    min-height: 0;
    position: relative;
    z-index: 2;
}}
.sim-map-card {{
    background: #0a1424;
    border: 1.5px solid rgba(255, 255, 255, 0.14);
    border-radius: 24px;
    padding: 16px;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}}
.sim-map-card svg {{
    width: 100%;
    height: 100%;
}}
.sim-3d-wrap {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    cursor: grab;
}}
.sim-3d-wrap:active {{ cursor: grabbing; }}
.sim-3d-wrap canvas {{ width: 100%; height: 100%; display: block; }}
.sim-map-toolbar {{
    position: absolute;
    top: 14px;
    left: 14px;
    right: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    z-index: 12;
    pointer-events: none;
}}
.sim-pill-group {{
    display: inline-flex;
    gap: 6px;
    background: rgba(10, 20, 36, 0.86);
    border: 1px solid rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(8px);
    padding: 5px;
    border-radius: 12px;
    pointer-events: auto;
}}
.sim-mode-btn {{
    background: transparent;
    border: none;
    color: #cbd5e1;
    padding: 6px 12px;
    border-radius: 8px;
    font-family: var(--font-mono);
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.18s ease;
}}
.sim-mode-btn:hover {{ color: #fff; background: rgba(255, 255, 255, 0.08); }}
.sim-mode-btn.active {{
    background: var(--teal-bright);
    color: #06211e;
}}
.sim-3d-tooltip {{
    position: absolute;
    left: 16px;
    bottom: 14px;
    z-index: 12;
    background: rgba(10, 20, 36, 0.88);
    border: 1px solid rgba(20, 184, 166, 0.45);
    border-radius: 12px;
    padding: 9px 14px;
    font-family: var(--font-mono);
    font-size: 12.5px;
    color: #e2e8f0;
    pointer-events: none;
    max-width: 72%;
}}
.sim-3d-tooltip strong {{ color: #5eead4; }}
.sim-controls-col {{
    display: flex;
    flex-direction: column;
    gap: 16px;
}}
.scenario-tabs {{
    display: flex;
    flex-direction: column;
    gap: 10px;
}}
.sc-btn {{
    background: rgba(255, 255, 255, 0.05);
    border: 1.5px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    padding: 13px 18px;
    color: #e2e8f0;
    cursor: pointer;
    text-align: left;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: var(--font-body);
    transition: all 0.2s ease;
}}
.sc-btn:hover {{ background: rgba(255, 255, 255, 0.1); }}
.sc-btn.active {{
    background: rgba(20, 184, 166, 0.18);
    border-color: var(--teal-bright);
    box-shadow: 0 0 0 1px var(--teal-bright);
}}
.sc-btn .sc-name {{ font-size: 16.5px; font-weight: 700; display: block; }}
.sc-btn .sc-meta {{ font-family: var(--font-mono); font-size: 13.5px; color: #94a3b8; margin-top: 2px; display: block; }}
.sc-btn.active .sc-meta {{ color: #5eead4; }}
.sim-hud {{
    background: rgba(255, 255, 255, 0.05);
    border: 1.5px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 18px 22px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    flex: 1;
}}
.hud-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
}}
.hud-stat {{
    background: rgba(0, 0, 0, 0.25);
    border-radius: 12px;
    padding: 12px 14px;
}}
.hud-stat .h-lbl {{ font-size: 12.5px; font-family: var(--font-mono); color: #94a3b8; text-transform: uppercase; }}
.hud-stat .h-val {{ font-family: var(--font-display); font-size: 28px; font-weight: 800; color: var(--white); margin-top: 4px; }}
.seg-readout {{
    background: rgba(20, 184, 166, 0.12);
    border: 1px solid rgba(20, 184, 166, 0.35);
    border-radius: 12px;
    padding: 13px 16px;
    font-size: 15.5px;
    color: #e2e8f0;
    line-height: 1.4;
}}
.player-bar {{
    display: flex;
    gap: 10px;
    align-items: center;
}}
.play-btn {{
    background: var(--teal-bright);
    color: #06211e;
    border: none;
    border-radius: 12px;
    padding: 11px 20px;
    font-family: var(--font-body);
    font-size: 15.5px;
    font-weight: 800;
    cursor: pointer;
    transition: transform 0.15s ease;
}}
.play-btn:hover {{ transform: scale(1.03); }}
.play-btn.sec {{
    background: rgba(255, 255, 255, 0.1);
    color: var(--white);
    font-weight: 600;
}}

/* ===========================================
   SLIDES 9-12 LAYOUTS
   =========================================== */
.full-fig-layout {{
    display: flex;
    flex-direction: column;
    gap: 20px;
    flex: 1;
    min-height: 0;
}}
.compare-strip {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
}}
.strip-pill {{
    border-radius: 16px;
    padding: 18px 26px;
    font-size: 19px;
    font-weight: 700;
    display: flex;
    justify-content: space-between;
    align-items: center;
}}
.kpi-3 {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
}}
.kpi-card-lg {{
    background: var(--white);
    border: 1.5px solid var(--border);
    border-radius: 20px;
    padding: 22px 26px;
}}
.kpi-card-lg .kv {{
    font-family: var(--font-display);
    font-size: 40px;
    font-weight: 800;
    line-height: 1.1;
}}
.kpi-card-lg .kt {{ font-size: 18px; font-weight: 700; color: var(--ink); margin-top: 6px; }}
.kpi-card-lg .ks {{ font-size: 15.5px; color: var(--ink-soft); margin-top: 6px; line-height: 1.4; }}

.split-equal {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 32px;
    flex: 1;
    min-height: 0;
}}
.limit-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-bottom: 18px;
}}
.limit-mini {{
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px 18px;
}}
.limit-mini h4 {{ font-size: 17px; color: var(--ink); margin-bottom: 6px; }}
.limit-mini p {{ font-size: 14.8px; line-height: 1.42; color: var(--ink-soft); }}

/* ===========================================
   PRESENTATION CHROME (OUTSIDE STAGE)
   =========================================== */
.deck-dock {{
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(12, 22, 39, 0.90);
    border: 1px solid rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(12px);
    padding: 6px 12px;
    border-radius: 999px;
    color: #e2e8f0;
    font-family: var(--font-mono);
    font-size: 12px;
    white-space: nowrap;
    max-width: 100%;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
}}
.dock-btn {{
    background: rgba(255, 255, 255, 0.08);
    border: none;
    color: #f8fafc;
    padding: 5px 10px;
    border-radius: 999px;
    cursor: pointer;
    font-family: var(--font-mono);
    font-size: 12px;
    font-weight: 600;
    transition: background 0.18s ease;
}}
.dock-btn:hover {{ background: rgba(20, 184, 166, 0.35); }}
.dock-progress {{
    width: 120px;
    height: 5px;
    background: rgba(255, 255, 255, 0.15);
    border-radius: 999px;
    overflow: hidden;
    cursor: pointer;
}}
@media (max-width: 640px) {{
    .deck-controls {{ bottom: 10px; max-width: calc(100vw - 16px); }}
    .deck-dock {{ gap: 5px; padding: 5px 8px; font-size: 11px; }}
    .dock-progress {{ width: 44px; }}
    .dock-btn {{ padding: 4px 8px; font-size: 11px; }}
    #btnFull {{ display: none; }}
}}
.dock-progress-fill {{
    height: 100%;
    background: var(--teal-bright);
    transition: width 0.3s ease;
}}

/* Inline Edit Hotzone (JS-controlled per frontend-slides rules) */
.edit-hotzone {{
    position: fixed;
    top: 0;
    left: 0;
    width: 90px;
    height: 90px;
    z-index: 10000;
    cursor: pointer;
}}
.edit-toggle {{
    position: fixed;
    top: 16px;
    left: 16px;
    z-index: 10001;
    background: rgba(12, 22, 39, 0.92);
    color: #fff;
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 999px;
    padding: 8px 16px;
    font-family: var(--font-mono);
    font-size: 13px;
    cursor: pointer;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.3s ease, background 0.2s ease;
}}
.edit-toggle.show,
.edit-toggle.active {{
    opacity: 1;
    pointer-events: auto;
}}
.edit-toggle.active {{
    background: var(--teal);
    border-color: var(--teal-bright);
}}
[contenteditable="true"] {{
    outline: 2px dashed var(--gold);
    outline-offset: 4px;
    border-radius: 6px;
}}

/* Speaker Notes Drawer */
.notes-drawer {{
    position: fixed;
    right: 22px;
    bottom: 76px;
    width: 440px;
    max-width: calc(100vw - 44px);
    background: rgba(12, 22, 39, 0.95);
    border: 1px solid rgba(20, 184, 166, 0.45);
    border-radius: 18px;
    padding: 18px 22px;
    color: #e2e8f0;
    font-size: 14px;
    line-height: 1.55;
    z-index: 1100;
    display: none;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
}}
.notes-drawer.open {{ display: block; }}
.notes-drawer .nd-title {{
    font-family: var(--font-mono);
    font-size: 12px;
    color: var(--teal-bright);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
}}

/* Overview Grid Modal */
.overview-modal {{
    position: fixed;
    inset: 0;
    background: rgba(7, 13, 24, 0.94);
    z-index: 1200;
    display: none;
    padding: 40px;
    overflow-y: auto;
}}
.overview-modal.open {{ display: block; }}
.overview-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 18px;
    max-width: 1260px;
    margin: 24px auto 0;
}}
.ov-item {{
    background: rgba(255, 255, 255, 0.06);
    border: 1.5px solid rgba(255, 255, 255, 0.14);
    border-radius: 14px;
    padding: 18px;
    color: #fff;
    cursor: pointer;
    transition: all 0.2s ease;
}}
.ov-item:hover, .ov-item.current {{
    border-color: var(--teal-bright);
    background: rgba(20, 184, 166, 0.16);
}}
.toast {{
    position: fixed;
    top: 20px;
    right: 24px;
    background: var(--teal);
    color: #fff;
    padding: 10px 18px;
    border-radius: 10px;
    font-family: var(--font-mono);
    font-size: 13px;
    z-index: 1300;
    opacity: 0;
    transition: opacity 0.25s ease;
    pointer-events: none;
}}
.toast.show {{ opacity: 1; }}
</style>
</head>
<body>

<!-- Inline Edit Hotzone & Toggle (Frontend Slides Pattern) -->
<div class="edit-hotzone" id="editHotzone" title="Arahkan kursor / tekan E untuk edit teks"></div>
<button class="edit-toggle" id="editToggle" title="Toggle Mode Edit (E) · Simpan HTML (Ctrl+S)">✏️ Edit Teks (E)</button>
<div class="toast" id="toast">Tersimpan</div>

<!-- Fixed 16:9 Stage Viewport -->
<div class="deck-viewport">
<main class="deck-stage" id="deckStage">

<!-- =================================================================
     SLIDE 1: HERO COVER (DARK CARTOGRAPHIC + ANIMATED SVG LOOP)
     ================================================================= -->
<section class="slide dark-theme active" data-title="Sampul & Identitas Kelompok">
    <div class="grid-overlay"></div>
    <svg class="cover-bg-svg" viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <path id="coverHeroPath" class="cover-flow-path" d="" fill="none" stroke="#14b8a6" stroke-width="5" stroke-linecap="round"/>
        <g id="coverBgRoads" stroke="rgba(148,163,184,0.35)" stroke-width="1.4"></g>
    </svg>
    <div class="slide-inner">
        <div class="cover-layout">
            <div class="cover-left">
                <div>
                    <div class="cover-badge reveal d1">FINAL PROJECT UAS · {GROUP_INFO["matkul"]}</div>
                    <h1 class="cover-title reveal d2" data-editable="true">Optimasi Rute Wisata Sehari <span>Kota Yogyakarta</span></h1>
                    <p class="cover-sub reveal d3" data-editable="true">
                        Pemodelan Graf Berarah Berbobot pada Jaringan Jalan Asli OpenStreetMap
                        Menggunakan <strong>Algoritma Dijkstra</strong> dan <strong>Travelling Salesperson Problem (TSP)</strong>
                    </p>
                    <div class="cover-kpis reveal d4">
                        <div class="cover-kpi">
                            <div class="cover-kpi-val teal" data-count="{osm['lscc_nodes']}" data-suffix="">{osm['lscc_nodes']:,}</div>
                            <div class="cover-kpi-lbl">Simpul Jalan OSM (LSCC)</div>
                        </div>
                        <div class="cover-kpi">
                            <div class="cover-kpi-val" data-count="{save_pct:.1f}" data-prefix="-" data-suffix="%">-{save_pct:.1f}%</div>
                            <div class="cover-kpi-lbl">Hemat Jarak &amp; BBM (37,90 km)</div>
                        </div>
                        <div class="cover-kpi">
                            <div class="cover-kpi-val" data-count="{save_time_b_pct:.1f}" data-prefix="-" data-suffix="%">-{save_time_b_pct:.1f}%</div>
                            <div class="cover-kpi-lbl">Hemat Waktu Tempuh (78,6 mnt)</div>
                        </div>
                    </div>
                </div>
                <div class="cover-meta reveal d5" data-editable="true">
                    {GROUP_INFO["institusi"]} &nbsp;·&nbsp; {GROUP_INFO["kelas"]} &nbsp;·&nbsp; {GROUP_INFO["tanggal"]}
                </div>
            </div>

            <aside class="cover-right reveal-scale d2">
                <div>
                    <div class="group-tag" data-editable="true">{GROUP_INFO["kelompok"]}</div>
                    <div class="group-sub">ANGGOTA KELOMPOK · TEKAN [E] UNTUK EDIT</div>
                    <div class="tugu3d-stage" id="cover3dStage" title="Arahkan kursor / seret untuk memutar Tugu Pal Putih 3D">
                        <div class="tugu3d-caption">
                            <span class="accent">V0 · Tugu Pal Putih 3D</span>
                            <span>Seret untuk putar 360°</span>
                        </div>
                    </div>
                    <div class="members-list">
                        {members_html}
                    </div>
                </div>
                <div class="cover-hint">
                    Navigasi: [← / →] Slide · [N] Catatan · [G] Grid · [F] Layar Penuh
                </div>
            </aside>
        </div>
    </div>
</section>

<!-- =================================================================
     SLIDE 2: PERMASALAHAN & TUJUAN
     ================================================================= -->
<section class="slide light-theme" data-title="Permasalahan & Tujuan Analisis">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1">
            <div class="kicker">01 · Latar Belakang &amp; Permasalahan</div>
            <h2 class="slide-title">Penyusunan rute secara naif memicu perjalanan bolak-balik dan penalti jalan satu arah</h2>
        </header>
        <div class="two-col-60-40">
            <div class="stack-3">
                <div class="card card-hover prob-card reveal d2">
                    <div class="prob-num" style="background:var(--coral-soft);color:var(--coral);">01</div>
                    <div>
                        <div class="prob-title">Rute Berdasarkan Popularitas / Rating Sering Bolak-Balik</div>
                        <div class="prob-desc">Wisatawan sehari (<em>one-day trip</em>) cenderung mengunjungi tempat dengan rating tertinggi dahulu tanpa melihat posisi geografis, memboroskan jarak &amp; BBM.</div>
                    </div>
                </div>
                <div class="card card-hover prob-card reveal d3">
                    <div class="prob-num" style="background:var(--amber-soft);color:var(--amber);">02</div>
                    <div>
                        <div class="prob-title">Dilema Klasik: Hemat Jarak (BBM) vs Waktu Tercepat</div>
                        <div class="prob-desc">Lintasan jarak terpendek kerap melewati jalan permukiman yang lambat, sedangkan jalan arteri/Ring Road lebih cepat walau jaraknya sedikit bertambah.</div>
                    </div>
                </div>
                <div class="card card-hover prob-card reveal d4">
                    <div class="prob-num" style="background:var(--teal-soft);color:var(--teal);">03</div>
                    <div>
                        <div class="prob-title">Rekayasa Jalan Satu Arah di Pusat Kota Yogyakarta</div>
                        <div class="prob-desc">Koridor Malioboro–Keraton–Mataram memiliki ribuan segmen satu arah. Jarak pergi A→B sering jauh berbeda dari B→A sehingga graf tak berarah tidak akurat.</div>
                    </div>
                </div>
            </div>
            <div class="goal-panel reveal d3">
                <div>
                    <div class="kicker" style="color:var(--gold);margin-bottom:14px;">Tujuan Analisis Graf</div>
                    <div class="goal-item"><div class="goal-idx">01</div><div class="goal-txt"><strong>Memodelkan jaringan jalan nyata</strong> Kota Yogyakarta sebagai graf berarah berbobot (<em>DiGraph</em>).</div></div>
                    <div class="goal-item"><div class="goal-idx">02</div><div class="goal-txt"><strong>Menghitung matriks jarak &amp; waktu</strong> antar 10 destinasi ikonik secara eksak via <strong>Dijkstra</strong>.</div></div>
                    <div class="goal-item"><div class="goal-idx">03</div><div class="goal-txt"><strong>Menemukan Sirkuit Hamilton minimum</strong> (start &amp; finish di Tugu Pal Putih) dengan <strong>TSP Held-Karp</strong>.</div></div>
                    <div class="goal-item"><div class="goal-idx">04</div><div class="goal-txt"><strong>Membandingkan 4 strategi nyata:</strong> Naif Rating, Nearest Neighbor, TSP Hemat BBM, dan TSP Tercepat.</div></div>
                </div>
                <div class="mono" style="font-size:14px;color:#94a3b8;padding-top:14px;border-top:1px solid rgba(255,255,255,0.1);">
                    Start &amp; Finish: V0 Tugu Pal Putih · 10 Destinasi Ikonik · Data Publik 100% Asli
                </div>
            </div>
        </div>
        <footer class="slide-footer">
            <span>Final Project UAS Teori Graf dan Aplikasinya · UNY TI J 2025</span>
            <span class="slide-num">02 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 3: SUMBER DATA PUBLIK & 10 DESTINASI
     ================================================================= -->
<section class="slide light-theme" data-title="Dataset Publik & 10 Destinasi">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1">
            <div class="kicker">02 · Sumber Data Publik &amp; Kualitas Data</div>
            <h2 class="slide-title">Memadukan 10 destinasi ikonik Kaggle dengan 46.565 simpul jalan nyata OpenStreetMap</h2>
        </header>
        <div class="source-grid reveal d2">
            <div class="source-card">
                <h3 style="color:var(--teal);">Dataset 1 · Indonesia Tourism Destination (Kaggle)</h3>
                <p>File <span class="mono">tourism_with_id.csv</span> (437 destinasi RI; 126 di Yogyakarta). Dipilih 10 destinasi ikonik tersebar ke seluruh penjuru kota · <span class="mono" style="font-size:14px;">kaggle.com/datasets/aprabowo/indonesia-tourism-destination</span></p>
            </div>
            <div class="source-card">
                <h3 style="color:var(--amber);">Dataset 2 · Jaringan Jalan Kota Yogyakarta (OpenStreetMap)</h3>
                <p>Diekstrak via Overpass API: <strong>{osm['total_ways']:,} ruas jalan</strong> ({osm['oneway_ways']:,} satu arah). LSCC aktif: <strong>{osm['lscc_nodes']:,} simpul</strong> &amp; <strong>{osm['lscc_edges']:,} sisi berarah</strong> · <span class="mono" style="font-size:14px;">openstreetmap.org</span></p>
            </div>
        </div>
        <div class="data-table-wrap reveal d3">
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Kode</th><th>Place ID</th><th>Nama Destinasi Wisata</th><th>Kategori</th><th>Rating</th><th>Koordinat (Lat, Lon)</th><th>Peran / Jarak Snap</th>
                    </tr>
                </thead>
                <tbody>
                    {dest_table_body}
                </tbody>
            </table>
        </div>
        <footer class="slide-footer">
            <span>Sumber: Kaggle Indonesia Tourism Destination (aprabowo); OpenStreetMap ODbL (2026)</span>
            <span class="slide-num">03 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 4: PEMODELAN GRAF DUA LAPIS
     ================================================================= -->
<section class="slide light-theme" data-title="Pemodelan Graf Dua Lapis">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1">
            <div class="kicker">03 · Pemodelan Teori Graf</div>
            <h2 class="slide-title">Pemodelan dua lapis mengubah jaringan jalan satu arah menjadi graf wisata lengkap asimetris</h2>
        </header>
        <div class="model-grid">
            <div class="layer-stack">
                <div class="card card-hover layer-card reveal d2">
                    <span class="pill pill-amber" style="width:fit-content;margin-bottom:10px;">LAPIS 1 · GRAF JARINGAN JALAN</span>
                    <h3>G<sub>jalan</sub> = (V, E, w<sub>jarak</sub>, w<sub>waktu</sub>)</h3>
                    <ul class="clean-list">
                        <li><strong>Simpul (V):</strong> {osm['lscc_nodes']:,} persimpangan &amp; titik ruas jalan OpenStreetMap.</li>
                        <li><strong>Sisi (E):</strong> {osm['lscc_edges']:,} segmen jalan berarah ({osm['oneway_edges_lscc']:,} sisi satu arah / <em>one-way</em>).</li>
                        <li><strong>Bobot Ganda:</strong> Panjang ruas jalan Haversine (meter) &amp; estimasi waktu tempuh per kelas jalan (16–48 km/jam).</li>
                        <li><strong>Konektivitas:</strong> Diekstrak <em>Largest Strongly Connected Component</em> (LSCC) agar seluruh simpul saling terjangkau.</li>
                    </ul>
                </div>
                <div class="card card-hover layer-card reveal d3" style="border-color:var(--teal);background:#f3fbfa;">
                    <span class="pill pill-teal" style="width:fit-content;margin-bottom:10px;">LAPIS 2 · GRAF LENGKAP WISATA</span>
                    <h3 style="color:var(--teal);">G<sub>wisata</sub> = (V&apos;, E&apos;, W)</h3>
                    <ul class="clean-list">
                        <li><strong>Simpul (V&apos;):</strong> 10 destinasi wisata terpilih (V0–V9) dipetakan (<em>snapping</em>) ke simpul jalan LSCC terdekat.</li>
                        <li><strong>Sisi (E&apos;):</strong> Graf lengkap berarah dengan 10 × 9 = <strong>90 sisi berarah</strong>.</li>
                        <li><strong>Matriks Bobot (W):</strong> Matriks jarak &amp; waktu 10×10 <strong>asimetris</strong> hasil Algoritma Dijkstra.</li>
                        <li><strong>Sasaran:</strong> Sirkuit Hamilton berbobot minimum (<em>Asymmetric TSP</em>) dari V0 kembali ke V0.</li>
                    </ul>
                </div>
            </div>
            <div class="fig-frame reveal-scale d3">
                <img src="fig1_peta_jaringan_osm.png" alt="Peta Jaringan Jalan OpenStreetMap Kota Yogyakarta">
            </div>
        </div>
        <footer class="slide-footer">
            <span>Catatan: Jalan berwarna oranye pada peta adalah 6.471 sisi satu arah (one-way) asli OpenStreetMap Yogyakarta</span>
            <span class="slide-num">04 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 5: KONSEP TEORI GRAF + INTERACTIVE COMPLEXITY EXPLORER
     ================================================================= -->
<section class="slide light-theme" data-title="Metode Dijkstra, TSP & Kompleksitas">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1">
            <div class="kicker">03 · Metode Teori Graf &amp; Eksplorasi Kompleksitas (Interaktif)</div>
            <h2 class="slide-title">Integrasi tepat Dijkstra + Held-Karp DP menjamin optimal global {speedup:.0f}× lebih cepat dari brute-force</h2>
        </header>
        <div class="algo-top">
            <div class="card algo-box reveal d2">
                <span class="pill pill-slate" style="margin-bottom:10px;">TAHAP 1 · SHORTEST PATH</span>
                <h3 style="color:var(--blue);">Algoritma Dijkstra (Min-Heap)</h3>
                <ul class="clean-list">
                    <li>Mencari lintasan terpendek <strong>titik-ke-titik (u → v)</strong> pada bobot non-negatif: <span class="mono bold">O((|V|+|E|) log |V|)</span>.</li>
                    <li>Dijalankan 90× untuk menyusun matriks jarak &amp; waktu asimetris beserta lintasan ruas jalan aslinya.</li>
                </ul>
            </div>
            <div class="card algo-box reveal d2" style="border-color:var(--teal);">
                <span class="pill pill-teal" style="margin-bottom:10px;">TAHAP 2 · SIRKUIT HAMILTON MINIMUM</span>
                <h3 style="color:var(--teal);">Asymmetric TSP · Dynamic Programming Held-Karp</h3>
                <ul class="clean-list">
                    <li>Menentukan urutan kunjungan <strong>seluruh simpul tepat sekali</strong> lalu kembali ke V0 (bukan fungsi Dijkstra!).</li>
                    <li>Pada N=10: Held-Karp selesai <strong>{opt_d['runtime_ms']:.2f} ms</strong> (optimal), sedangkan Brute-Force <strong>{opt_d['bruteforce_ms']:.1f} ms</strong> &amp; Nearest Neighbor meleset <strong>+8,0%</strong>.</li>
                </ul>
            </div>
        </div>

        <!-- LIVE INTERACTIVE COMPLEXITY EXPLORER -->
        <div class="complexity-lab reveal d3">
            <div>
                <div class="kicker" style="color:var(--gold);margin-bottom:6px;">⚡ Simulasi Interaktif Kompleksitas Waktu</div>
                <div class="slider-head">
                    <span style="font-size:21px;font-weight:700;color:#e2e8f0;">Jumlah Destinasi (N):</span>
                    <span class="n-badge" id="compNVal">10</span>
                </div>
                <input type="range" min="5" max="15" value="10" class="n-slider" id="compSlider" aria-label="Jumlah destinasi N">
                <div class="verdict-box" id="compVerdict"></div>
            </div>
            <div>
                <div class="bar-row">
                    <div class="bar-meta"><span><strong>Nearest Neighbor</strong> <span class="mono" style="color:#fbbf24;">O(n²)</span> · Greedy (tidak optimal)</span><span class="mono bold" id="opNN">100 op</span></div>
                    <div class="bar-track"><div class="bar-fill" id="barNN" style="width:12%;background:#f59e0b;"></div></div>
                </div>
                <div class="bar-row">
                    <div class="bar-meta"><span><strong>Held-Karp DP ★</strong> <span class="mono" style="color:#5eead4;">O(n² · 2ⁿ)</span> · Optimal Global</span><span class="mono bold" id="opHK">102.400 op</span></div>
                    <div class="bar-track"><div class="bar-fill" id="barHK" style="width:45%;background:#14b8a6;"></div></div>
                </div>
                <div class="bar-row">
                    <div class="bar-meta"><span><strong>Brute-Force Permutasi</strong> <span class="mono" style="color:#f87171;">O((n−1)!)</span> · Optimal (lambat)</span><span class="mono bold" id="opBF">362.880 rute</span></div>
                    <div class="bar-track"><div class="bar-fill" id="barBF" style="width:82%;background:#ef4444;"></div></div>
                </div>
            </div>
        </div>

        <footer class="slide-footer">
            <span>Tips Demo: Geser slider N ke 15 untuk melihat ledakan faktorial Brute-Force (87,1 miliar rute) vs Held-Karp!</span>
            <span class="slide-num">05 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 6: LANGKAH PENYELESAIAN & IMPLEMENTASI PYTHON
     ================================================================= -->
<section class="slide light-theme" data-title="Pipeline & Implementasi Python">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1">
            <div class="kicker">04 · Langkah Penyelesaian &amp; Perangkat Lunak</div>
            <h2 class="slide-title">Pipeline Python + NetworkX memvalidasi perhitungan Dijkstra dan TSP secara eksak</h2>
        </header>
        <div class="flow-5 reveal d2">
            <div class="flow-step"><div class="flow-num">STEP 01</div><div class="flow-title">Akuisisi Data</div><div class="flow-desc">Muat 10 POI Kaggle &amp; jaringan jalan OSM Yogyakarta via Overpass API.</div></div>
            <div class="flow-step"><div class="flow-num">STEP 02</div><div class="flow-title">Konstruksi Graf</div><div class="flow-desc">Bangun DiGraph berbobot ganda, ekstrak LSCC, &amp; snapping 10 destinasi.</div></div>
            <div class="flow-step highlight"><div class="flow-num">STEP 03</div><div class="flow-title">Dijkstra 90×</div><div class="flow-desc">Hitung jarak &amp; waktu semua pasangan (u,v) + validasi silang NetworkX.</div></div>
            <div class="flow-step highlight"><div class="flow-num">STEP 04</div><div class="flow-title">Optimasi TSP</div><div class="flow-desc">Jalankan Held-Karp (Skenario A &amp; B), Nearest Neighbor, &amp; Urutan Naif.</div></div>
            <div class="flow-step"><div class="flow-num">STEP 05</div><div class="flow-title">Visualisasi</div><div class="flow-desc">Hasilkan peta OSM, heatmap matriks, graf TSP, &amp; simulator interaktif.</div></div>
        </div>
        <div class="code-layout">
            <div class="code-card reveal d3">
                <div class="code-head">
                    <span>analisis_rute_wisata_jogja.py</span>
                    <span>Python 3.11 · NetworkX · NumPy · Matplotlib</span>
                </div>
<pre><span class="kw">def</span> <span class="fn">dijkstra_shortest_path</span>(G, source, target, weight=<span class="str">"distance_m"</span>):
    dist, prev, pq, visited = {{source: 0.0}}, {{}}, [(0.0, source)], set()
    <span class="kw">while</span> pq:
        cur_d, u = heapq.heappop(pq)
        <span class="kw">if</span> u <span class="kw">in</span> visited: <span class="kw">continue</span>
        visited.add(u)
        <span class="kw">if</span> u == target: <span class="kw">break</span>
        <span class="kw">for</span> v, data <span class="kw">in</span> G[u].items():
            nd = cur_d + data[weight]
            <span class="kw">if</span> nd &lt; dist.get(v, float(<span class="str">"inf"</span>)):
                dist[v], prev[v] = nd, u
                heapq.heappush(pq, (nd, v))
    <span class="kw">return</span> dist[target], reconstruct_path(prev, target)

<span class="cm"># Validasi otomatis terhadap library NetworkX &amp; solusi Held-Karp DP O(n^2 * 2^n)</span>
<span class="kw">assert</span> abs(d_m - nx.dijkstra_path_length(G, src, dst, weight=<span class="str">"distance_m"</span>)) &lt; 1e-6
tour_opt, total_km = <span class="fn">tsp_held_karp_exact</span>(dist_matrix_km, start=0)</pre>
            </div>
            <div class="card reveal d4" style="display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                    <span class="pill pill-teal" style="margin-bottom:14px;">VALIDASI GANDA 100%</span>
                    <h3 style="font-size:23px;margin-bottom:14px;">Reproduksibilitas &amp; Verifikasi</h3>
                    <ul class="clean-list">
                        <li><strong>Dijkstra Custom = NetworkX:</strong> Seluruh 90 pasangan jarak &amp; 90 pasangan waktu lulus <span class="mono">assert &lt; 1e-6</span>.</li>
                        <li><strong>Held-Karp = Brute-Force:</strong> Total jarak <strong>37,90 km</strong> terverifikasi identik terhadap seluruh 362.880 permutasi.</li>
                        <li><strong>Zero Black-Box:</strong> Algoritma inti ditulis eksplisit agar transparan &amp; dapat diaudit dosen.</li>
                    </ul>
                </div>
                <div style="background:#f1f5f9;border-radius:14px;padding:14px 18px;font-family:var(--font-mono);font-size:14px;color:var(--ink);">
                    Total runtime Dijkstra 90×: <strong>~14 detik</strong><br>
                    Total runtime Held-Karp TSP: <strong>{opt_d['runtime_ms']:.2f} ms</strong>
                </div>
            </div>
        </div>
        <footer class="slide-footer">
            <span>Berkas program lengkap dilampirkan sebagai analisis_rute_wisata_jogja.py</span>
            <span class="slide-num">06 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 7: INTERACTIVE ASYMMETRIC DISTANCE MATRIX 10x10
     ================================================================= -->
<section class="slide light-theme" data-title="Matriks Jarak Dijkstra (Interaktif)">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1">
            <div class="kicker">05 · Hasil Tahap 1 — Matriks Jarak Dijkstra (Klik / Hover Sel!)</div>
            <h2 class="slide-title">Jalan satu arah membuat 35 dari 45 pasangan destinasi bersifat asimetris hingga 1,52 km</h2>
        </header>
        <div class="matrix-layout">
            <div class="matrix-card reveal d2">
                <table class="dmat" id="interactiveMatrix"></table>
            </div>
            <div class="inspector-panel reveal d3">
                <div class="inspect-card">
                    <div>
                        <div class="kicker" style="color:var(--gold);margin-bottom:8px;">Inspektor Asimetri Langsung</div>
                        <div id="inspTitle" style="font-family:var(--font-display);font-size:27px;font-weight:700;line-height:1.25;">V7 Kawasan Malioboro ↔ V3 Taman Sari</div>
                        <div class="inspect-pair">
                            <div class="dir-box">
                                <div class="lbl" id="inspFwdLbl">V7 → V3 (Pergi)</div>
                                <div class="val" id="inspFwdVal" style="color:#5eead4;">2.48 km</div>
                            </div>
                            <div class="dir-box">
                                <div class="lbl" id="inspRevLbl">V3 → V7 (Pulang)</div>
                                <div class="val" id="inspRevVal" style="color:#fbbf24;">4.00 km</div>
                            </div>
                        </div>
                        <div id="inspDelta" style="background:rgba(220,38,38,0.22);border:1px solid rgba(248,113,113,0.45);border-radius:12px;padding:12px 16px;font-family:var(--font-mono);font-size:16px;color:#fecaca;font-weight:700;">
                            Selisih Δ = 1.52 km (+61.3% lebih jauh saat pulang!)
                        </div>
                    </div>
                    <p style="font-size:15.5px;line-height:1.48;color:#cbd5e1;margin-top:16px;">
                        Koridor <strong>Jl. Malioboro</strong> satu arah ke selatan membuat perjalanan menuju Keraton &amp; Taman Sari sangat singkat, sedangkan arah baliknya wajib memutar lewat Jl. Mataram / Jl. Bhayangkara.
                    </p>
                </div>
                <div class="preset-btns" id="asymPresets"></div>
            </div>
        </div>
        <footer class="slide-footer">
            <span>Kotak bergaris merah = 3 pasangan paling asimetris · Klik sel mana saja di matriks untuk membandingkan arah pergi vs pulang</span>
            <span class="slide-num">07 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 8: LIVE INTERACTIVE ANIMATED YOGYAKARTA ROUTE SIMULATOR (DARK)
     ================================================================= -->
<section class="slide dark-theme" data-title="Simulator Animasi Rute Yogyakarta (Live)">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1" style="margin-bottom:20px;">
            <div class="kicker">05 · Demo Interaktif — Simulasi Rute Nyata OpenStreetMap Yogyakarta</div>
            <h2 class="slide-title">Bandingkan langsung lintasan kendaraan antar 5 strategi di jalan asli Yogyakarta</h2>
        </header>
        <div class="sim-layout">
            <div class="sim-map-card reveal-scale d2" id="simMapCard">
                <div class="sim-map-toolbar">
                    <div class="sim-pill-group">
                        <button class="sim-mode-btn active" id="btnView3D">Diorama 3D</button>
                        <button class="sim-mode-btn" id="btnView2D">Peta 2D</button>
                    </div>
                    <div class="sim-pill-group" id="cam3dControls">
                        <button class="sim-mode-btn active" data-cam="iso">Orbit 3D</button>
                        <button class="sim-mode-btn" data-cam="top">Atas</button>
                        <button class="sim-mode-btn" data-cam="follow">Ikuti Mobil</button>
                    </div>
                </div>
                <div class="sim-3d-wrap" id="sim3dContainer"></div>
                <svg id="simSvg" viewBox="0 0 1000 820" preserveAspectRatio="xMidYMid meet" style="display:none;">
                    <g id="simRoadsTwo" stroke="rgba(148,163,184,0.22)" stroke-width="1.25"></g>
                    <g id="simRoadsOne" stroke="rgba(245,158,11,0.34)" stroke-width="1.35"></g>
                    <g id="simTrailFull"></g>
                    <g id="simTrailActive"></g>
                    <g id="simNodes"></g>
                    <g id="simVehicle" style="display:none;">
                        <circle id="vehPulse" r="16" fill="#14b8a6" opacity="0.35"></circle>
                        <circle id="vehDot" r="8.5" fill="#ffffff" stroke="#14b8a6" stroke-width="4"></circle>
                    </g>
                </svg>
                <div class="sim-3d-tooltip" id="sim3dTooltip">
                    <strong>Diorama 3D OpenStreetMap Yogyakarta</strong> · Seret: Putar 360° · Scroll: Zoom · Klik landmark 3D untuk detail
                </div>
            </div>
            <div class="sim-controls-col reveal d3">
                <div class="scenario-tabs" id="scenarioTabs"></div>
                <div class="sim-hud">
                    <div class="hud-grid">
                        <div class="hud-stat">
                            <div class="h-lbl">Odometer</div>
                            <div class="h-val" id="hudDist">0.00 km</div>
                        </div>
                        <div class="hud-stat">
                            <div class="h-lbl">Waktu Jalan</div>
                            <div class="h-val" id="hudTime">0.0 mnt</div>
                        </div>
                        <div class="hud-stat">
                            <div class="h-lbl">Est. BBM</div>
                            <div class="h-val" id="hudFuel">0.00 L</div>
                        </div>
                    </div>
                    <div class="seg-readout" id="segReadout">
                        Tekan <strong>▶ Putar Animasi</strong> untuk menyaksikan lintasan kendaraan menelusuri jalan nyata OpenStreetMap Yogyakarta.
                    </div>
                    <div class="player-bar">
                        <button class="play-btn" id="btnPlay">▶ Putar Animasi</button>
                        <button class="play-btn sec" id="btnStep">Segmen Berikut →</button>
                        <button class="play-btn sec" id="btnReset">↺ Ulang</button>
                        <button class="play-btn sec mono" id="btnSpeed" style="margin-left:auto;">1×</button>
                    </div>
                </div>
            </div>
        </div>
        <footer class="slide-footer">
            <span>Garis kuning samar = ruas jalan satu arah OSM · Klik skenario di kanan untuk melihat perbedaan jalur &amp; arah putaran</span>
            <span class="slide-num">08 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 9: VISUALISASI PETA RUTE NYATA (NAIF VS OPTIMAL)
     ================================================================= -->
<section class="slide light-theme" data-title="Perbandingan Peta: Naif vs Optimal">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1" style="margin-bottom:20px;">
            <div class="kicker">05 · Bukti Visual pada Jaringan Jalan Aktual</div>
            <h2 class="slide-title">Rute Dijkstra + TSP mengubah lintasan bersilangan 52,96 km menjadi putaran rapi 37,90 km (-28,4%)</h2>
        </header>
        <div class="full-fig-layout">
            <div class="fig-frame reveal-scale d2" style="flex:1;min-height:0;">
                <img src="fig4_peta_rute_perbandingan.png" alt="Perbandingan Rute Naif vs Dijkstra + TSP di Peta Yogyakarta">
            </div>
            <div class="compare-strip reveal d3">
                <div class="strip-pill" style="background:var(--coral-soft);color:var(--coral);border:1.5px solid #fca5a5;">
                    <span>Rute Naif (Rating): {naive['dist_km']:.2f} km · {naive['time_min']:.1f} mnt · {naive['fuel_liter']:.2f} L</span>
                    <span class="mono">BOLAK-BALIK</span>
                </div>
                <div class="strip-pill" style="background:var(--teal-soft);color:var(--teal);border:1.5px solid #5eead4;">
                    <span>Dijkstra + TSP: {opt_d['dist_km']:.2f} km · {opt_d['time_min']:.1f} mnt · {opt_d['fuel_liter']:.2f} L</span>
                    <span class="mono">HEMAT {save_km:.2f} KM (-{save_pct:.1f}%)</span>
                </div>
            </div>
        </div>
        <footer class="slide-footer">
            <span>Urutan optimal: V0 Tugu → V7 Malioboro → V1 Keraton → V3 Taman Sari → V5 Code → V9 Lepen → V4 Gembira Loka → V8 Tambakboyo → V6 Monjali → V2 SKE → V0</span>
            <span class="slide-num">09 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 10: EVALUASI SKENARIO & DILEMA BBM VS WAKTU
     ================================================================= -->
<section class="slide light-theme" data-title="Dilema BBM vs Waktu & Benchmark">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1" style="margin-bottom:20px;">
            <div class="kicker">05 · Evaluasi Kinerja &amp; Trade-Off BBM vs Waktu</div>
            <h2 class="slide-title">Pengubahan bobot jarak ke waktu membuktikan dilema BBM vs waktu: +1,91 km menghemat 20,4 menit</h2>
        </header>
        <div class="full-fig-layout">
            <div class="fig-frame reveal-scale d2" style="flex:1;min-height:0;">
                <img src="fig5_perbandingan_skenario.png" alt="Grafik Perbandingan 4 Skenario dan Benchmark Runtime TSP">
            </div>
            <div class="kpi-3 reveal d3">
                <div class="kpi-card-lg card-hover">
                    <div class="kv" style="color:var(--teal);">-{save_pct:.1f}% Jarak &amp; BBM</div>
                    <div class="kt">Skenario A · Hemat BBM</div>
                    <div class="ks">{opt_d['dist_km']:.2f} km ({opt_d['fuel_liter']:.2f} L / Rp {opt_d['fuel_cost_idr']:,}) — menghemat {save_km:.2f} km &amp; 24,2 menit dibanding rute naif.</div>
                </div>
                <div class="kpi-card-lg card-hover">
                    <div class="kv" style="color:var(--blue);">-{save_time_b_pct:.1f}% Waktu</div>
                    <div class="kt">Skenario B · Rute Tercepat</div>
                    <div class="ks">{opt_t['time_min']:.1f} menit ({opt_t['dist_km']:.2f} km, hanya +1,91 km) — 20,4 menit (-20,6%) lebih cepat dari Skenario A via arteri/Ring Road!</div>
                </div>
                <div class="kpi-card-lg card-hover">
                    <div class="kv" style="color:var(--amber);">{speedup:.0f}× Lebih Cepat</div>
                    <div class="kt">Keunggulan Held-Karp DP</div>
                    <div class="ks">Selesai {opt_d['runtime_ms']:.2f} ms vs Brute-Force {opt_d['bruteforce_ms']:.1f} ms; Nearest Neighbor meleset +8,0% ({nn['dist_km']:.2f} km).</div>
                </div>
            </div>
        </div>
        <footer class="slide-footer">
            <span>Asumsi estimasi BBM: 12 km/liter Pertalite Rp 10.000/L · Kebalikan arah putaran menambah +1,04 km (38,93 km)</span>
            <span class="slide-num">10 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 11: MAKNA PRAKTIS & KETERBATASAN ANALISIS
     ================================================================= -->
<section class="slide light-theme" data-title="Makna Hasil & Keterbatasan">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1">
            <div class="kicker">06 · Makna Praktis, Keterbatasan &amp; Pengembangan</div>
            <h2 class="slide-title">Rekomendasi praktis bagi wisatawan sekaligus transparansi keterbatasan model</h2>
        </header>
        <div class="split-equal">
            <div class="card reveal d2" style="display:flex;flex-direction:column;justify-content:space-between;border-color:var(--teal);">
                <div>
                    <span class="pill pill-teal" style="margin-bottom:14px;">REKOMENDASI PRAKTIS</span>
                    <h3 style="font-size:25px;margin-bottom:18px;color:var(--ink);">Bagaimana Analisis Menjawab Masalah Sehari-hari?</h3>
                    <ul class="clean-list" style="gap:16px;">
                        <li><strong>Ikuti arus satu arah sejak awal:</strong> Mulai dari <em>Tugu → Malioboro → Keraton → Taman Sari</em> agar searah arus selatan; membalik arah menambah penalti <strong>+1,04 km</strong>.</li>
                        <li><strong>Adaptif sesuai prioritas perjalanan:</strong> Pilih <strong>Skenario A</strong> (37,90 km) untuk wisata santai hemat BBM, atau <strong>Skenario B</strong> (78,6 mnt) saat mengejar waktu via Ring Road.</li>
                        <li><strong>Dampak bagi agen travel:</strong> Pemangkasan 28,4% jarak tempuh langsung menekan biaya BBM &amp; waktu berkendara harian.</li>
                        <li><strong>Validasi graf berarah:</strong> Kota padat jalur satu arah wajib dimodelkan sebagai <em>Asymmetric TSP</em>, bukan graf tak berarah.</li>
                    </ul>
                </div>
                <div style="background:var(--teal-soft);color:var(--teal);border-radius:14px;padding:16px 20px;font-weight:700;font-size:17px;">
                    Hemat hingga Rp 12.556 BBM &amp; 44,5 menit di jalan dalam satu hari wisata!
                </div>
            </div>

            <div class="card reveal d3" style="display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                    <span class="pill pill-amber" style="margin-bottom:14px;">KETERBATASAN &amp; FUTURE WORK</span>
                    <div class="limit-grid">
                        <div class="limit-mini">
                            <h4>1. Bobot Waktu Statis</h4>
                            <p>Estimasi waktu memakai kecepatan rata-rata per kelas jalan OSM (16–48 km/jam), belum memakai kemacetan <em>real-time</em> akhir pekan.</p>
                        </div>
                        <div class="limit-mini">
                            <h4>2. Tanpa Time Windows</h4>
                            <p>Model TSP klasik belum membatasi jam buka/tutup museum (mis. Keraton tutup 14.00 WIB) dan lama kunjungan per titik.</p>
                        </div>
                        <div class="limit-mini">
                            <h4>3. Snapshot &amp; Snapping</h4>
                            <p>Koordinat POI Kaggle bersifat <em>snapshot</em> dan dipetakan ke simpul jalan OSM terdekat berjarak 9,5–152,4 m.</p>
                        </div>
                        <div class="limit-mini">
                            <h4>4. BBM Konstan (12 km/L)</h4>
                            <p>Belum memperhitungkan konsumsi ekstra akibat <em>stop-and-go</em> di lampu merah atau kepadatan lalu lintas.</p>
                        </div>
                    </div>
                </div>
                <div style="background:var(--dark-bg);color:var(--white);border-radius:16px;padding:18px 22px;">
                    <div class="mono" style="font-size:13.5px;color:#5eead4;font-weight:700;margin-bottom:6px;">PENGEMBANGAN LANJUTAN</div>
                    <div style="font-size:16.5px;line-height:1.45;color:#e2e8f0;">
                        Integrasi <strong>Time-Dependent Dijkstra</strong> (API lalu lintas live) &amp; ekstensi ke <strong>TSP with Time Windows (TSPTW)</strong> / multi-armada VRP.
                    </div>
                </div>
            </div>
        </div>
        <footer class="slide-footer">
            <span>Transparansi sumber data &amp; asumsi model sesuai standar evaluasi ilmiah</span>
            <span class="slide-num">11 / 12</span>
        </footer>
    </div>
</section>

<!-- =================================================================
     SLIDE 12: KESIMPULAN UTAMA, LINK DATASET & Q&A (DARK CLOSING)
     ================================================================= -->
<section class="slide dark-theme" data-title="Kesimpulan, Link Dataset & Q&A">
    <div class="grid-overlay"></div>
    <div class="slide-inner">
        <header class="slide-header reveal d1">
            <div class="kicker">07 · Kesimpulan &amp; Sumber Publik — Siap untuk Sesi Tanya Jawab</div>
            <h2 class="slide-title">Integrasi Dijkstra + Held-Karp TSP memangkas jarak 28,4% dan waktu hingga 36,2%</h2>
        </header>
        <div class="split-equal" style="margin-bottom:26px;">
            <div class="card-dark reveal d2" style="display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                    <div class="kicker" style="color:#5eead4;margin-bottom:16px;">3 Kesimpulan Utama</div>
                    <div class="goal-item"><div class="goal-idx">01</div><div class="goal-txt"><strong>Graf Berarah Mutlak Diperlukan:</strong> 35/45 pasangan destinasi di Yogyakarta asimetris hingga 1,52 km; membalik arah tur menambah +1,04 km.</div></div>
                    <div class="goal-item"><div class="goal-idx">02</div><div class="goal-txt"><strong>Penghematan Nyata &amp; Adaptif:</strong> Skenario A menekan jarak 52,96 → <strong>37,90 km (-28,4%)</strong>; Skenario B menekan waktu 123,2 → <strong>78,6 menit (-36,2%)</strong>.</div></div>
                    <div class="goal-item"><div class="goal-idx">03</div><div class="goal-txt"><strong>Held-Karp Optimal &amp; Cepat:</strong> Menjamin solusi global dalam <strong>{opt_d['runtime_ms']:.2f} ms</strong> ({speedup:.0f}× lebih cepat dari Brute-Force &amp; 8% lebih hemat dari Nearest Neighbor).</div></div>
                </div>
            </div>

            <div class="card-dark reveal d3" style="display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                    <div class="kicker" style="color:var(--gold);margin-bottom:16px;">Link Database Publik &amp; Referensi</div>
                    <ul class="clean-list" style="gap:14px;">
                        <li style="color:#e2e8f0;"><strong style="color:#5eead4;">Repositori GitHub (Data &amp; Kode):</strong><br><span class="mono" style="font-size:15px;">https://github.com/Rafif-keren/uas-teori-graf-wisata-jogja</span></li>
                        <li style="color:#e2e8f0;"><strong style="color:#5eead4;">Kaggle Destinasi Wisata:</strong><br><span class="mono" style="font-size:15px;">https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination</span></li>
                        <li style="color:#e2e8f0;"><strong style="color:#5eead4;">OpenStreetMap (Jaringan Jalan):</strong><br><span class="mono" style="font-size:15px;">https://www.openstreetmap.org/ · download.geofabrik.de/asia/indonesia.html</span></li>
                        <li style="color:#cbd5e1;"><strong style="color:#fff;">Munir, R. (2005).</strong> <em>Matematika Diskrit.</em> Bandung: Informatika Bandung.</li>
                        <li style="color:#cbd5e1;"><strong style="color:#fff;">Rosen, K. H. (2003).</strong> <em>Discrete Mathematics and Its Applications.</em> McGraw-Hill.</li>
                        <li style="color:#cbd5e1;"><strong style="color:#fff;">Bondy &amp; Murty (1977).</strong> <em>Graph Theory with Applications.</em> Macmillan Press.</li>
                    </ul>
                </div>
                <div style="background:rgba(245,158,11,0.14);border:1px solid rgba(245,158,11,0.45);border-radius:14px;padding:16px 20px;font-size:17px;color:#fef3c7;">
                    <strong>Berkas Classroom:</strong> Slide (.pptx &amp; .pdf) · Syntax Python · Link Database Publik · Versi HTML Interaktif
                </div>
            </div>
        </div>
        <footer class="slide-footer">
            <span>Terima kasih atas perhatiannya — Silakan ajukan pertanyaan atau coba kembali Simulator Rute pada Slide 8</span>
            <span class="slide-num">12 / 12</span>
        </footer>
    </div>
</section>

</main>
</div>

<!-- Floating Presentation Controls (Outside 1920x1080 Stage) -->
<nav class="deck-controls" aria-label="Navigasi Presentasi">
    <div class="deck-dock">
        <button class="dock-btn" id="navPrev" title="Slide Sebelumnya (←)">←</button>
        <span id="dockCounter">01 / 12</span>
        <div class="dock-progress" id="dockProgress" title="Klik untuk lompat slide">
            <div class="dock-progress-fill" id="dockProgressFill" style="width:8.3%;"></div>
        </div>
        <button class="dock-btn" id="navNext" title="Slide Berikutnya (→ / Space)">→</button>
        <button class="dock-btn" id="btnOverview" title="Lihat Semua Slide (G)">Grid (G)</button>
        <button class="dock-btn" id="btnNotes" title="Catatan Presenter (N)">Notes (N)</button>
        <button class="dock-btn" id="btnFull" title="Layar Penuh (F)">⛶ (F)</button>
    </div>
</nav>

<!-- Speaker Notes Drawer -->
<aside class="notes-drawer" id="notesDrawer">
    <div class="nd-title">
        <span>Catatan Presenter (Target 10–15 Menit)</span>
        <span style="cursor:pointer;" id="closeNotes">✕</span>
    </div>
    <div id="notesBody"></div>
</aside>

<!-- Overview Grid Modal -->
<div class="overview-modal" id="overviewModal">
    <div style="max-width:1260px;margin:0 auto;display:flex;justify-content:space-between;align-items:center;color:#fff;">
        <h2 style="font-family:var(--font-display);font-size:30px;">Daftar Slide Presentasi (12 Slide)</h2>
        <button class="dock-btn" id="closeOverview" style="padding:10px 18px;font-size:14px;">Tutup (Esc)</button>
    </div>
    <div class="overview-grid" id="overviewGrid"></div>
</div>

<script>
/* ===========================================
   EMBEDDED REAL ANALYSIS DATA (OSM + KAGGLE)
   =========================================== */
const ROUTE_DATA = {embedded_json};
const SPEAKER_NOTES = {notes_json};
const TOP_ASYM = {top_asym_json};

/* ===========================================
   1. SLIDE PRESENTATION CONTROLLER (FIXED 1920x1080 STAGE)
   =========================================== */
class SlidePresentation {{
    constructor() {{
        this.slides = Array.from(document.querySelectorAll('.slide'));
        this.stage = document.getElementById('deckStage');
        this.current = 0;
        this.wheelLock = false;
        this.setupStageScale();
        this.setupNavigation();
        this.buildOverview();
        const m = location.hash.match(/slide=(\\d+)/);
        const startIdx = m ? Math.max(0, Math.min(this.slides.length - 1, parseInt(m[1], 10) - 1)) : 0;
        this.showSlide(startIdx);
    }}

    setupStageScale() {{
        const update = () => {{
            const vw = Math.min(window.innerWidth, document.documentElement.clientWidth || window.innerWidth);
            const vh = Math.min(window.innerHeight, document.documentElement.clientHeight || window.innerHeight);
            const factor = Math.min(vw / 1920, vh / 1080);
            const x = (vw - 1920 * factor) / 2;
            const y = (vh - 1080 * factor) / 2;
            this.stage.style.transform = `translate(${{x}}px, ${{y}}px) scale(${{factor}})`;
        }};
        update();
        window.addEventListener('resize', update);
        if (window.visualViewport) window.visualViewport.addEventListener('resize', update);
    }}

    showSlide(idx) {{
        const target = Math.max(0, Math.min(idx, this.slides.length - 1));
        this.current = target;
        this.slides.forEach((el, i) => {{
            const isAct = i === target;
            el.classList.toggle('active', isAct);
            el.classList.toggle('visible', isAct);
        }});
        const num = String(target + 1).padStart(2, '0');
        document.getElementById('dockCounter').textContent = `${{num}} / ${{this.slides.length}}`;
        document.getElementById('dockProgressFill').style.width = `${{((target + 1) / this.slides.length) * 100}}%`;
        document.getElementById('notesBody').textContent = SPEAKER_NOTES[target] || '';
        document.querySelectorAll('.ov-item').forEach((el, i) => el.classList.toggle('current', i === target));

        if (target === 0) animateCoverCounters();
        if (window.jogja3D) window.jogja3D.setActiveSlide(target);
        if (target === 7 && window.routeSim && !window.routeSim.hasAutoPlayed) {{
            window.routeSim.hasAutoPlayed = true;
            window.routeSim.play();
        }}
    }}

    next() {{ this.showSlide(this.current + 1); }}
    prev() {{ this.showSlide(this.current - 1); }}

    setupNavigation() {{
        document.getElementById('navNext').addEventListener('click', () => this.next());
        document.getElementById('navPrev').addEventListener('click', () => this.prev());
        document.getElementById('dockProgress').addEventListener('click', (e) => {{
            const rect = e.currentTarget.getBoundingClientRect();
            const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
            this.showSlide(Math.floor(ratio * this.slides.length));
        }});

        document.addEventListener('keydown', (e) => {{
            if (e.target.isContentEditable || e.target.tagName === 'INPUT') return;
            if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {{ e.preventDefault(); this.next(); }}
            else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); this.prev(); }}
            else if (e.key === 'Home') {{ e.preventDefault(); this.showSlide(0); }}
            else if (e.key === 'End') {{ e.preventDefault(); this.showSlide(this.slides.length - 1); }}
            else if (e.key === 'n' || e.key === 'N') {{ toggleNotes(); }}
            else if (e.key === 'g' || e.key === 'G') {{ toggleOverview(); }}
            else if (e.key === 'f' || e.key === 'F') {{ toggleFullscreen(); }}
            else if (e.key === 'Escape') {{ document.getElementById('overviewModal').classList.remove('open'); }}
        }});

        // Touch swipe support
        let startX = 0;
        document.addEventListener('touchstart', (e) => {{ startX = e.touches[0].clientX; }}, {{ passive: true }});
        document.addEventListener('touchend', (e) => {{
            const dx = e.changedTouches[0].clientX - startX;
            if (Math.abs(dx) > 60) {{ dx < 0 ? this.next() : this.prev(); }}
        }}, {{ passive: true }});

        // Mouse wheel navigation (throttled; ignore inside 3D canvas so scroll zooms camera)
        document.addEventListener('wheel', (e) => {{
            if (e.target.closest('#sim3dContainer') || e.target.closest('#cover3dStage')) return;
            if (document.getElementById('overviewModal').classList.contains('open')) return;
            if (this.wheelLock || Math.abs(e.deltaY) < 25) return;
            this.wheelLock = true;
            e.deltaY > 0 ? this.next() : this.prev();
            setTimeout(() => {{ this.wheelLock = false; }}, 450);
        }}, {{ passive: true }});
    }}

    buildOverview() {{
        const grid = document.getElementById('overviewGrid');
        this.slides.forEach((s, i) => {{
            const div = document.createElement('div');
            div.className = 'ov-item';
            div.innerHTML = `<div class="mono" style="color:#5eead4;font-size:13px;margin-bottom:6px;">SLIDE ${{String(i+1).padStart(2,'0')}}</div><div style="font-weight:700;font-size:16px;">${{s.dataset.title || ''}}</div>`;
            div.addEventListener('click', () => {{
                this.showSlide(i);
                document.getElementById('overviewModal').classList.remove('open');
            }});
            grid.appendChild(div);
        }});
    }}
}}

function toggleNotes() {{ document.getElementById('notesDrawer').classList.toggle('open'); }}
function toggleOverview() {{ document.getElementById('overviewModal').classList.toggle('open'); }}
function toggleFullscreen() {{
    if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
    else document.exitFullscreen?.();
}}
document.getElementById('btnNotes').addEventListener('click', toggleNotes);
document.getElementById('closeNotes').addEventListener('click', toggleNotes);
document.getElementById('btnOverview').addEventListener('click', toggleOverview);
document.getElementById('closeOverview').addEventListener('click', toggleOverview);
document.getElementById('btnFull').addEventListener('click', toggleFullscreen);

function showToast(msg) {{
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 2200);
}}

/* ===========================================
   2. INLINE EDIT MODE (JS HOVER HOTZONE + LOCALSTORAGE + CTRL+S)
   =========================================== */
class InlineEditor {{
    constructor() {{
        this.isActive = false;
        this.editables = Array.from(document.querySelectorAll('[data-editable="true"]'));
        this.toggleBtn = document.getElementById('editToggle');
        this.hotzone = document.getElementById('editHotzone');
        this.hideTimer = null;
        this.restoreSaved();
        this.bindEvents();
    }}

    toggleEditMode() {{
        this.isActive = !this.isActive;
        this.toggleBtn.classList.toggle('active', this.isActive);
        this.toggleBtn.classList.toggle('show', this.isActive);
        this.toggleBtn.textContent = this.isActive ? '✅ Selesai Edit (E) · Ctrl+S Simpan' : '✏️ Edit Teks (E)';
        this.editables.forEach((el) => {{
            el.contentEditable = this.isActive ? 'true' : 'false';
        }});
        showToast(this.isActive ? 'Mode Edit Aktif — Klik Nama/NIM untuk ubah' : 'Perubahan disimpan otomatis di browser');
    }}

    restoreSaved() {{
        try {{
            const saved = JSON.parse(localStorage.getItem('jogja_graf_edits_v2') || '{{}}');
            this.editables.forEach((el, idx) => {{
                if (saved[idx] !== undefined) el.innerHTML = saved[idx];
            }});
        }} catch (_) {{}}
    }}

    saveLocal() {{
        const map = {{}};
        this.editables.forEach((el, idx) => {{ map[idx] = el.innerHTML; }});
        try {{ localStorage.setItem('jogja_graf_edits_v2', JSON.stringify(map)); }} catch (_) {{}}
    }}

    downloadHtml() {{
        const wasActive = this.isActive;
        if (wasActive) this.toggleEditMode();
        const blob = new Blob(['<!DOCTYPE html>\\n' + document.documentElement.outerHTML], {{ type: 'text/html;charset=utf-8' }});
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'Presentasi_Interaktif_Wisata_Jogja.html';
        a.click();
        URL.revokeObjectURL(a.href);
        showToast('File HTML hasil edit berhasil diunduh!');
    }}

    bindEvents() {{
        this.editables.forEach((el) => el.addEventListener('input', () => this.saveLocal()));
        this.toggleBtn.addEventListener('click', () => this.toggleEditMode());
        this.hotzone.addEventListener('click', () => this.toggleEditMode());
        this.hotzone.addEventListener('mouseenter', () => {{ clearTimeout(this.hideTimer); this.toggleBtn.classList.add('show'); }});
        this.hotzone.addEventListener('mouseleave', () => {{
            this.hideTimer = setTimeout(() => {{ if (!this.isActive) this.toggleBtn.classList.remove('show'); }}, 400);
        }});
        this.toggleBtn.addEventListener('mouseenter', () => clearTimeout(this.hideTimer));
        this.toggleBtn.addEventListener('mouseleave', () => {{
            this.hideTimer = setTimeout(() => {{ if (!this.isActive) this.toggleBtn.classList.remove('show'); }}, 400);
        }});
        document.addEventListener('keydown', (e) => {{
            if ((e.key === 'e' || e.key === 'E') && !e.target.isContentEditable && e.target.tagName !== 'INPUT') {{
                this.toggleEditMode();
            }}
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {{
                e.preventDefault();
                this.saveLocal();
                this.downloadHtml();
            }}
        }});
    }}
}}

/* ===========================================
   3. COVER BACKGROUND ROUTE & COUNTER ANIMATION
   =========================================== */
function initCoverArt() {{
    const bgG = document.getElementById('coverBgRoads');
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('fill', 'none');
    p.setAttribute('d', ROUTE_DATA.bg_two_way.slice(0, 1200).map(([x1, y1, x2, y2]) =>
        `M${{(x1 * 1.92).toFixed(1)}},${{(y1 * 1.32).toFixed(1)}}L${{(x2 * 1.92).toFixed(1)}},${{(y2 * 1.32).toFixed(1)}}`
    ).join(''));
    bgG.appendChild(p);

    const pts = [];
    ROUTE_DATA.scenarios.tsp_dist.segments.forEach((seg) => {{
        seg.pts.forEach(([x, y]) => pts.push(`${{(x * 1.92).toFixed(1)}},${{(y * 1.32).toFixed(1)}}`));
    }});
    if (pts.length) document.getElementById('coverHeroPath').setAttribute('d', 'M ' + pts.join(' L '));
}}

function animateCoverCounters() {{
    document.querySelectorAll('[data-count]').forEach((el) => {{
        const target = parseFloat(el.dataset.count);
        const isFloat = String(el.dataset.count).includes('.');
        const prefix = el.dataset.prefix || '';
        const suffix = el.dataset.suffix || '';
        const start = performance.now();
        const dur = 900;
        const tick = (now) => {{
            const p = Math.min(1, (now - start) / dur);
            const eased = 1 - Math.pow(1 - p, 3);
            const cur = target * eased;
            el.textContent = prefix + (isFloat ? cur.toFixed(1).replace('.', ',') : Math.round(cur).toLocaleString('id-ID')) + suffix;
            if (p < 1) requestAnimationFrame(tick);
        }};
        requestAnimationFrame(tick);
    }});
}}

/* ===========================================
   4. SLIDE 5 — INTERACTIVE BIG-O COMPLEXITY EXPLORER
   =========================================== */
function initComplexityLab() {{
    const slider = document.getElementById('compSlider');
    const nVal = document.getElementById('compNVal');
    const opNN = document.getElementById('opNN');
    const opHK = document.getElementById('opHK');
    const opBF = document.getElementById('opBF');
    const barNN = document.getElementById('barNN');
    const barHK = document.getElementById('barHK');
    const barBF = document.getElementById('barBF');
    const verdict = document.getElementById('compVerdict');

    const fact = (k) => {{ let r = 1; for (let i = 2; i <= k; i++) r *= i; return r; }};
    const fmt = (v) => {{
        if (v >= 1e9) return (v / 1e9).toFixed(1).replace('.', ',') + ' Miliar';
        if (v >= 1e6) return (v / 1e6).toFixed(1).replace('.', ',') + ' Juta';
        return Math.round(v).toLocaleString('id-ID');
    }};

    const update = () => {{
        const n = parseInt(slider.value, 10);
        nVal.textContent = n;
        const nnOps = n * n;
        const hkOps = n * n * Math.pow(2, n);
        const bfOps = fact(n - 1);

        opNN.textContent = `${{fmt(nnOps)}} op`;
        opHK.textContent = `${{fmt(hkOps)}} op`;
        opBF.textContent = `${{fmt(bfOps)}} rute`;

        const maxLog = Math.log10(Math.max(bfOps, hkOps, 100));
        barNN.style.width = `${{Math.max(8, (Math.log10(nnOps) / maxLog) * 100)}}%`;
        barHK.style.width = `${{Math.max(14, (Math.log10(hkOps) / maxLog) * 100)}}%`;
        barBF.style.width = `${{Math.max(18, (Math.log10(bfOps) / maxLog) * 100)}}%`;

        if (n <= 9) {{
            verdict.innerHTML = `Pada <strong>N=${{n}}</strong>, semua metode masih cepat (&lt;0,1 dtk), namun Nearest Neighbor tidak menjamin optimal.`;
        }} else if (n === 10) {{
            verdict.innerHTML = `<strong>Studi Kasus Kita (N=10):</strong> Held-Karp (<strong>{opt_d['runtime_ms']:.2f} ms</strong>) sudah <strong>{speedup:.0f}× lebih cepat</strong> daripada Brute-Force (${{fmt(bfOps)}} permutasi = {opt_d['bruteforce_ms']:.1f} ms).`;
        }} else {{
            const ratio = Math.round(bfOps / hkOps);
            verdict.innerHTML = `Pada <strong>N=${{n}}</strong>, Brute-Force meledak ke <strong>${{fmt(bfOps)}} rute</strong> (~${{ratio.toLocaleString('id-ID')}}× lebih banyak dari Held-Karp)! Held-Karp DP tetap praktis (&lt;1 detik).`;
        }}
    }};
    slider.addEventListener('input', update);
    update();
}}

/* ===========================================
   5. SLIDE 7 — INTERACTIVE ASYMMETRIC MATRIX 10x10
   =========================================== */
function initInteractiveMatrix() {{
    const tbl = document.getElementById('interactiveMatrix');
    const dests = ROUTE_DATA.destinations;
    const mat = ROUTE_DATA.dist_matrix;
    const n = dests.length;
    const vmax = Math.max(...mat.flat());

    // Identify top 3 asymmetric pairs
    const pairs = [];
    for (let i = 0; i < n; i++) {{
        for (let j = i + 1; j < n; j++) {{
            pairs.push({{ diff: Math.abs(mat[i][j] - mat[j][i]), i, j, fwd: mat[i][j], rev: mat[j][i] }});
        }}
    }}
    pairs.sort((a, b) => b.diff - a.diff);
    const topSet = new Set();
    pairs.slice(0, 3).forEach((p) => {{ topSet.add(`${{p.i}}-${{p.j}}`); topSet.add(`${{p.j}}-${{p.i}}`); }});

    let html = '<thead><tr><th>Asal \\ Tujuan</th>';
    dests.forEach((d) => {{ html += `<th>${{d.code}}</th>`; }});
    html += '</tr></thead><tbody>';
    for (let i = 0; i < n; i++) {{
        html += `<tr><th class="row-hdr">${{dests[i].code}} ${{dests[i].short}}</th>`;
        for (let j = 0; j < n; j++) {{
            const v = mat[i][j];
            const ratio = v / vmax;
            const bg = i === j ? '#f1f5f9' : `rgba(15, 118, 110, ${{(0.08 + ratio * 0.78).toFixed(2)}})`;
            const fg = ratio > 0.55 ? '#ffffff' : '#132038';
            const asymCls = topSet.has(`${{i}}-${{j}}`) ? 'cell-asym' : '';
            html += `<td class="${{asymCls}}" data-i="${{i}}" data-j="${{j}}" style="background:${{bg}};color:${{fg}};">${{i===j ? '—' : v.toFixed(2)}}</td>`;
        }}
        html += '</tr>';
    }}
    html += '</tbody>';
    tbl.innerHTML = html;

    const selectPair = (i, j) => {{
        if (i === j) return;
        tbl.querySelectorAll('td').forEach((td) => td.classList.remove('cell-active', 'cell-mirror'));
        tbl.querySelector(`td[data-i="${{i}}"][data-j="${{j}}"]`)?.classList.add('cell-active');
        tbl.querySelector(`td[data-i="${{j}}"][data-j="${{i}}"]`)?.classList.add('cell-mirror');

        const d1 = dests[i], d2 = dests[j];
        const fwd = mat[i][j], rev = mat[j][i];
        const diff = Math.abs(fwd - rev);
        const pct = Math.min(fwd, rev) > 0 ? (diff / Math.min(fwd, rev) * 100) : 0;

        document.getElementById('inspTitle').textContent = `${{d1.code}} ${{d1.short}} ↔ ${{d2.code}} ${{d2.short}}`;
        document.getElementById('inspFwdLbl').textContent = `${{d1.code}} → ${{d2.code}} (Pergi)`;
        document.getElementById('inspRevLbl').textContent = `${{d2.code}} → ${{d1.code}} (Pulang)`;
        document.getElementById('inspFwdVal').textContent = `${{fwd.toFixed(2)}} km`;
        document.getElementById('inspRevVal').textContent = `${{rev.toFixed(2)}} km`;
        document.getElementById('inspDelta').textContent = diff > 0.05
            ? `Selisih Δ = ${{diff.toFixed(2)}} km (+${{pct.toFixed(1)}}% lebih jauh di salah satu arah!)`
            : `Hampir simetris (Δ = ${{diff.toFixed(2)}} km · didominasi jalan 2 arah)`;
    }};

    tbl.addEventListener('click', (e) => {{
        const td = e.target.closest('td[data-i]');
        if (td) selectPair(+td.dataset.i, +td.dataset.j);
    }});

    const presetsEl = document.getElementById('asymPresets');
    pairs.slice(0, 3).forEach((p, idx) => {{
        const btn = document.createElement('button');
        btn.className = 'preset-btn' + (idx === 0 ? ' active' : '');
        btn.innerHTML = `<span>#${{idx+1}} ${{dests[p.i].code}} ${{dests[p.i].short}} ↔ ${{dests[p.j].code}} ${{dests[p.j].short}}</span><span class="mono">Δ ${{p.diff.toFixed(2)}} km</span>`;
        btn.addEventListener('click', () => {{
            presetsEl.querySelectorAll('.preset-btn').forEach((b) => b.classList.remove('active'));
            btn.classList.add('active');
            selectPair(p.i, p.j);
        }});
        presetsEl.appendChild(btn);
    }});

    selectPair(pairs[0].i, pairs[0].j);
}}

/* ===========================================
   6. SLIDE 8 — LIVE ANIMATED YOGYAKARTA ROUTE SIMULATOR
   =========================================== */
class YogyakartaRouteSimulator {{
    constructor() {{
        this.keys = ['tsp_dist', 'tsp_time', 'naive', 'nn', 'reverse'];
        this.activeKey = 'tsp_dist';
        this.playing = false;
        this.hasAutoPlayed = false;
        this.speedMult = 1;
        this.segIdx = 0;
        this.segProgress = 0;
        this.lastFrame = 0;
        this.rafId = null;

        this.renderStaticMap();
        this.renderTabs();
        this.bindControls();
        this.loadScenario('tsp_dist', false);
    }}

    svgEl(tag, attrs = {{}}) {{
        const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
        for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
        return el;
    }}

    renderStaticMap() {{
        const g2 = document.getElementById('simRoadsTwo');
        const g1 = document.getElementById('simRoadsOne');
        g2.appendChild(this.svgEl('path', {{
            fill: 'none',
            d: ROUTE_DATA.bg_two_way.map(([x1, y1, x2, y2]) => `M${{x1}},${{y1}}L${{x2}},${{y2}}`).join('')
        }}));
        g1.appendChild(this.svgEl('path', {{
            fill: 'none',
            d: ROUTE_DATA.bg_one_way.map(([x1, y1, x2, y2]) => `M${{x1}},${{y1}}L${{x2}},${{y2}}`).join('')
        }}));

        const gNodes = document.getElementById('simNodes');
        const labelOffsets = {{
            V0: [14, -12], V1: [16, 4], V2: [14, 0], V3: [-14, 18],
            V4: [-14, 24], V5: [14, 6], V6: [14, -10], V7: [16, -6], V8: [-14, 18], V9: [14, 6]
        }};
        ROUTE_DATA.destinations.forEach((d, idx) => {{
            const isDepot = idx === 0;
            const grp = this.svgEl('g', {{ class: 'sim-node' }});
            grp.appendChild(this.svgEl('circle', {{
                cx: d.x, cy: d.y, r: isDepot ? 13 : 10,
                fill: isDepot ? '#dc2626' : '#0f172a',
                stroke: '#ffffff', 'stroke-width': 2.5
            }}));
            const txtCode = this.svgEl('text', {{
                x: d.x, y: d.y + 4, 'text-anchor': 'middle',
                fill: '#ffffff', 'font-family': 'JetBrains Mono', 'font-size': 9.5, 'font-weight': 700
            }});
            txtCode.textContent = d.code;
            grp.appendChild(txtCode);

            const [dx, dy] = labelOffsets[d.code] || [14, 0];
            const anchor = dx >= 0 ? 'start' : 'end';
            const lbl = this.svgEl('text', {{
                x: d.x + dx, y: d.y + dy, 'text-anchor': anchor,
                fill: isDepot ? '#fca5a5' : '#e2e8f0',
                'font-family': 'Plus Jakarta Sans', 'font-size': 12.5, 'font-weight': 700,
                stroke: '#0a1424', 'stroke-width': 3.5, 'paint-order': 'stroke'
            }});
            lbl.textContent = d.short;
            grp.appendChild(lbl);
            gNodes.appendChild(grp);
        }});
    }}

    renderTabs() {{
        const wrap = document.getElementById('scenarioTabs');
        this.keys.forEach((k) => {{
            const sc = ROUTE_DATA.scenarios[k];
            const btn = document.createElement('button');
            btn.className = 'sc-btn' + (k === this.activeKey ? ' active' : '');
            btn.dataset.key = k;
            btn.innerHTML = `
                <div>
                    <span class="sc-name">${{sc.label}}</span>
                    <span class="sc-meta">${{sc.dist_km.toFixed(2)}} km · ${{sc.time_min.toFixed(1)}} mnt · ${{sc.fuel_l.toFixed(2)}} L</span>
                </div>
                <span class="pill" style="background:${{sc.color}}33;color:#fff;border:1px solid ${{sc.color}};">${{sc.badge}}</span>
            `;
            btn.addEventListener('click', () => this.loadScenario(k, true));
            wrap.appendChild(btn);
        }});
    }}

    loadScenario(key, autoPlay) {{
        this.pause();
        this.activeKey = key;
        const sc = ROUTE_DATA.scenarios[key];
        document.querySelectorAll('.sc-btn').forEach((b) => b.classList.toggle('active', b.dataset.key === key));

        // Precompute polyline distances per segment
        this.segments = sc.segments.map((seg) => {{
            const cum = [0];
            for (let i = 1; i < seg.pts.length; i++) {{
                const dx = seg.pts[i][0] - seg.pts[i-1][0];
                const dy = seg.pts[i][1] - seg.pts[i-1][1];
                cum.push(cum[i-1] + Math.hypot(dx, dy));
            }}
            return {{ ...seg, cum, totalPx: Math.max(cum[cum.length - 1], 1) }};
        }});

        // Draw faint full preview path
        const gFull = document.getElementById('simTrailFull');
        gFull.innerHTML = '';
        this.segments.forEach((seg) => {{
            const dStr = 'M ' + seg.pts.map((p) => `${{p[0]}},${{p[1]}}`).join(' L ');
            gFull.appendChild(this.svgEl('path', {{
                d: dStr, fill: 'none', stroke: sc.color, 'stroke-width': 3, opacity: 0.24, 'stroke-linecap': 'round'
            }}));
        }});

        // Prepare active animated paths
        const gAct = document.getElementById('simTrailActive');
        gAct.innerHTML = '';
        this.activePaths = this.segments.map((seg) => {{
            const dStr = 'M ' + seg.pts.map((p) => `${{p[0]}},${{p[1]}}`).join(' L ');
            const pEl = this.svgEl('path', {{
                d: dStr, fill: 'none', stroke: sc.color, 'stroke-width': 4.8,
                'stroke-linecap': 'round', 'stroke-linejoin': 'round',
                'stroke-dasharray': seg.totalPx, 'stroke-dashoffset': seg.totalPx
            }});
            gAct.appendChild(pEl);
            return pEl;
        }});

        document.getElementById('vehPulse').setAttribute('fill', sc.color);
        document.getElementById('vehDot').setAttribute('stroke', sc.color);

        this.segIdx = 0;
        this.segProgress = 0;
        if (window.jogja3D) window.jogja3D.setScenario(key, this.segments, sc.color);
        this.updateVisualState();
        if (autoPlay) this.play();
    }}

    pointAt(seg, frac) {{
        const target = frac * seg.totalPx;
        for (let i = 1; i < seg.cum.length; i++) {{
            if (seg.cum[i] >= target) {{
                const span = Math.max(seg.cum[i] - seg.cum[i-1], 0.001);
                const t = (target - seg.cum[i-1]) / span;
                const x = seg.pts[i-1][0] + (seg.pts[i][0] - seg.pts[i-1][0]) * t;
                const y = seg.pts[i-1][1] + (seg.pts[i][1] - seg.pts[i-1][1]) * t;
                return [x, y];
            }}
        }}
        return seg.pts[seg.pts.length - 1];
    }}

    updateVisualState() {{
        let accDist = 0, accTime = 0;
        this.segments.forEach((seg, i) => {{
            if (i < this.segIdx) {{
                this.activePaths[i].setAttribute('stroke-dashoffset', '0');
                accDist += seg.dist_km;
                accTime += seg.time_min;
            }} else if (i === this.segIdx) {{
                this.activePaths[i].setAttribute('stroke-dashoffset', String(seg.totalPx * (1 - this.segProgress)));
                accDist += seg.dist_km * this.segProgress;
                accTime += seg.time_min * this.segProgress;
            }} else {{
                this.activePaths[i].setAttribute('stroke-dashoffset', String(seg.totalPx));
            }}
        }});

        const sc = ROUTE_DATA.scenarios[this.activeKey];
        document.getElementById('hudDist').textContent = `${{accDist.toFixed(2)}} km`;
        document.getElementById('hudTime').textContent = `${{accTime.toFixed(1)}} mnt`;
        document.getElementById('hudFuel').textContent = `${{(accDist / 12.0).toFixed(2)}} L`;

        const veh = document.getElementById('simVehicle');
        if (this.segIdx < this.segments.length) {{
            const curSeg = this.segments[this.segIdx];
            const [vx, vy] = this.pointAt(curSeg, this.segProgress);
            const [nx, ny] = this.pointAt(curSeg, Math.min(1, this.segProgress + 0.03));
            veh.style.display = 'block';
            veh.setAttribute('transform', `translate(${{vx.toFixed(1)}}, ${{vy.toFixed(1)}})`);
            if (window.jogja3D) window.jogja3D.updateVehicle(vx, vy, nx, ny, this.segIdx, this.segProgress);
            document.getElementById('segReadout').innerHTML =
                `<strong>Segmen #${{curSeg.step}} / ${{this.segments.length}}:</strong> ${{curSeg.from}} → ${{curSeg.to}}<br>` +
                `<span class="mono" style="color:#5eead4;">Jarak segmen: ${{curSeg.dist_km.toFixed(2)}} km · Waktu: ${{curSeg.time_min.toFixed(1)}} menit</span>`;
        }} else {{
            const lastPt = this.segments[this.segments.length - 1].pts.slice(-1)[0];
            veh.style.display = 'block';
            veh.setAttribute('transform', `translate(${{lastPt[0]}}, ${{lastPt[1]}})`);
            if (window.jogja3D) window.jogja3D.updateVehicle(lastPt[0], lastPt[1], lastPt[0], lastPt[1], this.segments.length, 1);
            document.getElementById('segReadout').innerHTML =
                `<strong>Selesai Kembali ke V0 Tugu Pal Putih!</strong><br>` +
                `<span class="mono" style="color:#5eead4;">Total: ${{sc.dist_km.toFixed(2)}} km · ${{sc.time_min.toFixed(1)}} mnt · Est. Rp ${{sc.cost_idr.toLocaleString('id-ID')}}</span>`;
        }}
    }}

    play() {{
        if (this.segIdx >= this.segments.length) {{ this.segIdx = 0; this.segProgress = 0; }}
        this.playing = true;
        document.getElementById('btnPlay').textContent = '⏸ Jeda';
        this.lastFrame = performance.now();
        const loop = (now) => {{
            if (!this.playing) return;
            const dt = Math.max(0, Math.min(0.05, (now - this.lastFrame) / 1000));
            this.lastFrame = now;
            if (this.segIdx < this.segments.length) {{
                const curSeg = this.segments[this.segIdx];
                // Speed proportional to pixel length so motion looks smooth across short & long legs
                const pxPerSec = 260 * this.speedMult;
                this.segProgress = Math.max(0, this.segProgress + (pxPerSec * dt) / Math.max(curSeg.totalPx, 40));
                if (this.segProgress >= 1) {{
                    this.segIdx += 1;
                    this.segProgress = 0;
                }}
                this.updateVisualState();
                this.rafId = requestAnimationFrame(loop);
            }} else {{
                this.updateVisualState();
                this.pause();
            }}
        }};
        this.rafId = requestAnimationFrame(loop);
    }}

    pause() {{
        this.playing = false;
        if (this.rafId) cancelAnimationFrame(this.rafId);
        document.getElementById('btnPlay').textContent = '▶ Putar Animasi';
    }}

    stepNext() {{
        this.pause();
        if (this.segIdx < this.segments.length) {{
            this.segIdx += 1;
            this.segProgress = 0;
        }} else {{
            this.segIdx = 0;
            this.segProgress = 0;
        }}
        this.updateVisualState();
    }}

    bindControls() {{
        document.getElementById('btnPlay').addEventListener('click', () => this.playing ? this.pause() : this.play());
        document.getElementById('btnStep').addEventListener('click', () => this.stepNext());
        document.getElementById('btnReset').addEventListener('click', () => {{ this.pause(); this.segIdx = 0; this.segProgress = 0; this.updateVisualState(); }});
        document.getElementById('btnSpeed').addEventListener('click', (e) => {{
            this.speedMult = this.speedMult === 1 ? 2 : (this.speedMult === 2 ? 4 : 1);
            e.currentTarget.textContent = `${{this.speedMult}}×`;
        }});
    }}
}}

/* ===========================================
   BOOT 2D PRESENTATION ENGINE
   =========================================== */
initCoverArt();
initComplexityLab();
initInteractiveMatrix();
window.routeSim = new YogyakartaRouteSimulator();
window.editor = new InlineEditor();
window.deck = new SlidePresentation();

// Fallback switcher 2D / 3D
window.setSimViewMode = function(mode) {{
    const is3d = mode === '3d' && Boolean(window.jogja3D);
    document.getElementById('sim3dContainer').style.display = is3d ? 'block' : 'none';
    document.getElementById('simSvg').style.display = is3d ? 'none' : 'block';
    document.getElementById('cam3dControls').style.display = is3d ? 'inline-flex' : 'none';
    document.getElementById('sim3dTooltip').style.display = is3d ? 'block' : 'none';
    document.getElementById('btnView3D').classList.toggle('active', is3d);
    document.getElementById('btnView2D').classList.toggle('active', !is3d);
}};
document.getElementById('btnView3D').addEventListener('click', () => window.setSimViewMode('3d'));
document.getElementById('btnView2D').addEventListener('click', () => window.setSimViewMode('2d'));
</script>

<!-- =================================================================
     THREE.JS r186 PROCEDURAL 3D ENGINE (TUGU PAL PUTIH + DIORAMA JOGJA 3D)
     Mengikuti best practices threejs-fundamentals, threejs-animation,
     threejs-interaction, img2threejs & 3d-orbit-inspect-demo.
     Otomatis fallback rapi ke Peta 2D jika browser offline.
     ================================================================= -->
<script type="module">
try {{
    const THREE = await import('three');
    const {{ OrbitControls }} = await import('three/addons/controls/OrbitControls.js');

    /* --- Shared PBR Materials --- */
    const matIvory = new THREE.MeshStandardMaterial({{ color: 0xf4efe6, roughness: 0.42, metalness: 0.08 }});
    const matGold = new THREE.MeshStandardMaterial({{ color: 0xe6a83a, roughness: 0.25, metalness: 0.82, emissive: 0x3b2405, emissiveIntensity: 0.25 }});
    const matTerracotta = new THREE.MeshStandardMaterial({{ color: 0xc2542d, roughness: 0.58, metalness: 0.06 }});
    const matTealWater = new THREE.MeshStandardMaterial({{ color: 0x0ea5a4, roughness: 0.18, metalness: 0.25, emissive: 0x064e4d, emissiveIntensity: 0.35 }});
    const matStone = new THREE.MeshStandardMaterial({{ color: 0x64748b, roughness: 0.72, metalness: 0.12 }});
    const matFoliage = new THREE.MeshStandardMaterial({{ color: 0x15803d, roughness: 0.75, metalness: 0.05 }});
    const matSlateDark = new THREE.MeshStandardMaterial({{ color: 0x1e293b, roughness: 0.55, metalness: 0.2 }});
    const matCream = new THREE.MeshStandardMaterial({{ color: 0xe7dec8, roughness: 0.55, metalness: 0.06 }});

    /* --- Procedural 3D Asset Builder: Tugu Pal Putih Jogja --- */
    function buildTuguPalPutih(scale = 1) {{
        const g = new THREE.Group();
        // Roundabout stone plaza
        const plaza = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.28, 0.16, 32), matStone);
        plaza.position.y = 0.08; plaza.receiveShadow = true; g.add(plaza);

        // Glowing golden-teal compass ring
        const ring = new THREE.Mesh(
            new THREE.TorusGeometry(1.06, 0.035, 12, 48),
            new THREE.MeshStandardMaterial({{ color: 0x14b8a6, emissive: 0x14b8a6, emissiveIntensity: 0.85, roughness: 0.2 }})
        );
        ring.rotation.x = Math.PI / 2; ring.position.y = 0.17; g.add(ring);

        // Stepped square pedestal (3 tiers)
        [[0.92, 0.22, 0.27], [0.74, 0.20, 0.48], [0.58, 0.22, 0.69]].forEach(([w, h, y]) => {{
            const tier = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), matIvory);
            tier.position.y = y; tier.castShadow = true; tier.receiveShadow = true; g.add(tier);
        }});
        // Gold ornamental molding band
        const band1 = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.06, 0.62), matGold);
        band1.position.y = 0.81; g.add(band1);

        // Main fluted square obelisk shaft
        const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.26, 1.35, 4), matIvory);
        shaft.rotation.y = Math.PI / 4; shaft.position.y = 1.50; shaft.castShadow = true; g.add(shaft);

        // Vertical gold spiral relief accent strips
        for (let k = 0; k < 4; k++) {{
            const rib = new THREE.Mesh(new THREE.BoxGeometry(0.035, 1.24, 0.035), matGold);
            const ang = (k * Math.PI) / 2;
            rib.position.set(Math.cos(ang) * 0.17, 1.48, Math.sin(ang) * 0.17);
            g.add(rib);
        }}

        // Upper capital cornice + gold collar
        const cap = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.14, 0.46), matIvory);
        cap.position.y = 2.22; cap.castShadow = true; g.add(cap);
        const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, 0.16, 16), matGold);
        collar.position.y = 2.36; g.add(collar);

        // Iconic golden flame finial (mustaka spire)
        const cone = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.46, 16), matGold);
        cone.position.y = 2.66; cone.castShadow = true; g.add(cone);
        const orb = new THREE.Mesh(new THREE.SphereGeometry(0.065, 14, 14), matGold);
        orb.position.y = 2.91; g.add(orb);

        g.scale.setScalar(scale);
        return g;
    }}

    /* --- Procedural 3D Asset Builders for all 9 Yogyakarta Landmarks --- */
    function buildKeratonJoglo() {{
        const g = new THREE.Group();
        const base = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.14, 1.05), matStone);
        base.position.y = 0.07; g.add(base);
        const hall = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.34, 0.82), matCream);
        hall.position.y = 0.31; hall.castShadow = true; g.add(hall);
        // Classic 2-tier Javanese Joglo roof
        const lowerRoof = new THREE.Mesh(new THREE.ConeGeometry(0.86, 0.30, 4), matTerracotta);
        lowerRoof.rotation.y = Math.PI / 4; lowerRoof.position.y = 0.62; lowerRoof.castShadow = true; g.add(lowerRoof);
        const upperRoof = new THREE.Mesh(new THREE.ConeGeometry(0.46, 0.46, 4), matTerracotta);
        upperRoof.rotation.y = Math.PI / 4; upperRoof.position.y = 0.96; upperRoof.castShadow = true; g.add(upperRoof);
        const finial = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 12), matGold);
        finial.position.y = 1.22; g.add(finial);
        return g;
    }}

    function buildMonjaliCone() {{
        const g = new THREE.Group();
        const moat = new THREE.Mesh(new THREE.CylinderGeometry(0.76, 0.80, 0.08, 28), matTealWater);
        moat.position.y = 0.04; g.add(moat);
        const plinth = new THREE.Mesh(new THREE.CylinderGeometry(0.60, 0.64, 0.16, 28), matStone);
        plinth.position.y = 0.14; g.add(plinth);
        const cone = new THREE.Mesh(new THREE.ConeGeometry(0.55, 1.15, 28), matIvory);
        cone.position.y = 0.78; cone.castShadow = true; g.add(cone);
        const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.08, 0.18, 12), matGold);
        tip.position.y = 1.40; g.add(tip);
        return g;
    }}

    function buildSKEFerrisWheel() {{
        const g = new THREE.Group();
        const legMat = matSlateDark;
        [-0.22, 0.22].forEach((z) => {{
            const leg1 = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.95, 8), legMat);
            leg1.position.set(-0.22, 0.44, z); leg1.rotation.z = -0.35; g.add(leg1);
            const leg2 = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.95, 8), legMat);
            leg2.position.set(0.22, 0.44, z); leg2.rotation.z = 0.35; g.add(leg2);
        }});
        const wheel = new THREE.Group();
        wheel.position.set(0, 0.92, 0);
        wheel.name = 'ferrisWheel';
        const rim = new THREE.Mesh(new THREE.TorusGeometry(0.58, 0.045, 10, 28), matGold);
        wheel.add(rim);
        for (let i = 0; i < 8; i++) {{
            const ang = (i * Math.PI) / 4;
            const spoke = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 1.14, 6), matIvory);
            spoke.rotation.z = ang; wheel.add(spoke);
            const pod = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.11, 0.12), i % 2 === 0 ? matTerracotta : matTealWater);
            pod.position.set(Math.cos(ang) * 0.58, Math.sin(ang) * 0.58, 0);
            wheel.add(pod);
        }}
        g.add(wheel);
        return g;
    }}

    function buildTamanSari() {{
        const g = new THREE.Group();
        const pool = new THREE.Mesh(new THREE.BoxGeometry(1.10, 0.12, 0.85), matTealWater);
        pool.position.y = 0.06; g.add(pool);
        const wall = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.32, 0.42), matCream);
        wall.position.set(0, 0.28, -0.18); wall.castShadow = true; g.add(wall);
        const tower = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.52, 0.36), matIvory);
        tower.position.set(0, 0.58, -0.18); tower.castShadow = true; g.add(tower);
        const roof = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.26, 4), matTerracotta);
        roof.rotation.y = Math.PI / 4; roof.position.set(0, 0.96, -0.18); g.add(roof);
        return g;
    }}

    function buildGembiraLoka() {{
        const g = new THREE.Group();
        const base = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.72, 0.12, 20), matFoliage);
        base.position.y = 0.06; g.add(base);
        const dome = new THREE.Mesh(new THREE.SphereGeometry(0.36, 18, 12, 0, Math.PI * 2, 0, Math.PI / 2), matCream);
        dome.position.set(-0.12, 0.12, 0); dome.castShadow = true; g.add(dome);
        [[0.32, 0.15], [0.22, -0.30], [-0.34, 0.28]].forEach(([x, z]) => {{
            const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.35, 6), matTerracotta);
            trunk.position.set(x, 0.28, z); g.add(trunk);
            const crown = new THREE.Mesh(new THREE.ConeGeometry(0.20, 0.46, 8), matFoliage);
            crown.position.set(x, 0.58, z); crown.castShadow = true; g.add(crown);
        }});
        return g;
    }}

    function buildMalioboroArcade() {{
        const g = new THREE.Group();
        const colors = [0xe07a5f, 0xf2cc8f, 0x3d85c6];
        [-0.36, 0, 0.36].forEach((x, idx) => {{
            const b = new THREE.Mesh(
                new THREE.BoxGeometry(0.30, 0.52 + idx * 0.12, 0.48),
                new THREE.MeshStandardMaterial({{ color: colors[idx], roughness: 0.55 }})
            );
            b.position.set(x, (0.52 + idx * 0.12) / 2, 0); b.castShadow = true; g.add(b);
            const r = new THREE.Mesh(new THREE.ConeGeometry(0.26, 0.22, 4), matTerracotta);
            r.rotation.y = Math.PI / 4; r.position.set(x, 0.52 + idx * 0.12 + 0.11, 0); g.add(r);
        }});
        return g;
    }}

    function buildVillageCode() {{
        const g = new THREE.Group();
        const river = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.08, 0.36), matTealWater);
        river.position.set(0, 0.04, 0.24); g.add(river);
        const palette = [0xef4444, 0xf59e0b, 0x3b82f6, 0x10b981];
        palette.forEach((hex, idx) => {{
            const x = -0.36 + idx * 0.24;
            const h = new THREE.Mesh(new THREE.BoxGeometry(0.20, 0.32, 0.24), new THREE.MeshStandardMaterial({{ color: hex, roughness: 0.6 }}));
            h.position.set(x, 0.20, -0.16); h.castShadow = true; g.add(h);
            const rf = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.18, 4), matTerracotta);
            rf.rotation.y = Math.PI / 4; rf.position.set(x, 0.44, -0.16); g.add(rf);
        }});
        return g;
    }}

    function buildWaterReservoir() {{
        const g = new THREE.Group();
        const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.74, 0.16, 20), matStone);
        rim.position.y = 0.08; g.add(rim);
        const lake = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.56, 0.18, 20), matTealWater);
        lake.position.y = 0.09; g.add(lake);
        const gazebo = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.26, 6), matTerracotta);
        gazebo.position.set(0.42, 0.42, -0.22); g.add(gazebo);
        const post = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.24, 6), matIvory);
        post.position.set(0.42, 0.22, -0.22); g.add(post);
        return g;
    }}

    function buildLandmarkByCode(code) {{
        switch (code) {{
            case 'V0': return buildTuguPalPutih(0.58);
            case 'V1': return buildKeratonJoglo();
            case 'V2': return buildSKEFerrisWheel();
            case 'V3': return buildTamanSari();
            case 'V4': return buildGembiraLoka();
            case 'V5': return buildVillageCode();
            case 'V6': return buildMonjaliCone();
            case 'V7': return buildMalioboroArcade();
            case 'V8': return buildWaterReservoir();
            case 'V9': return buildWaterReservoir();
            default: return buildTuguPalPutih(0.45);
        }}
    }}

    /* --- Procedural 3D Miniature Tourist Shuttle Vehicle --- */
    function buildTouristCar3D() {{
        const g = new THREE.Group();
        const bodyMat = new THREE.MeshStandardMaterial({{ color: 0x14b8a6, roughness: 0.3, metalness: 0.35, emissive: 0x0d9488, emissiveIntensity: 0.25 }});
        const glassMat = new THREE.MeshStandardMaterial({{ color: 0x0f172a, roughness: 0.15, metalness: 0.8 }});
        const wheelMat = new THREE.MeshStandardMaterial({{ color: 0x111827, roughness: 0.8 }});

        const chassis = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.18, 0.72), bodyMat);
        chassis.position.y = 0.15; chassis.castShadow = true; g.add(chassis);
        const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.16, 0.40), glassMat);
        cabin.position.set(0, 0.30, -0.04); cabin.castShadow = true; g.add(cabin);
        const roof = new THREE.Mesh(new THREE.BoxGeometry(0.33, 0.04, 0.41), matIvory);
        roof.position.set(0, 0.39, -0.04); g.add(roof);

        [[-0.20, 0.22], [0.20, 0.22], [-0.20, -0.22], [0.20, -0.22]].forEach(([x, z]) => {{
            const w = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.06, 12), wheelMat);
            w.rotation.z = Math.PI / 2; w.position.set(x, 0.08, z); g.add(w);
        }});
        // Headlight glow
        const hlMat = new THREE.MeshBasicMaterial({{ color: 0xfef08a }});
        [-0.12, 0.12].forEach((x) => {{
            const hl = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 8), hlMat);
            hl.position.set(x, 0.16, 0.36); g.add(hl);
        }});
        const halo = new THREE.Mesh(
            new THREE.RingGeometry(0.42, 0.56, 24),
            new THREE.MeshBasicMaterial({{ color: 0x5eead4, side: THREE.DoubleSide, transparent: true, opacity: 0.65 }})
        );
        halo.rotation.x = -Math.PI / 2; halo.position.y = 0.03; g.add(halo);
        return g;
    }}

    /* --- Floating Canvas Label Sprite --- */
    function makeLabelSprite(code, name, isDepot) {{
        const c = document.createElement('canvas');
        c.width = 420; c.height = 84;
        const ctx = c.getContext('2d');
        ctx.fillStyle = isDepot ? 'rgba(220,38,38,0.92)' : 'rgba(13,24,41,0.90)';
        ctx.strokeStyle = isDepot ? '#fca5a5' : '#5eead4';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(6, 10, 408, 64, 18);
        ctx.fill(); ctx.stroke();
        ctx.font = '700 30px "Plus Jakarta Sans", sans-serif';
        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`${{code}} · ${{name}}`, 210, 43);
        const tex = new THREE.CanvasTexture(c);
        tex.colorSpace = THREE.SRGBColorSpace;
        const spr = new THREE.Sprite(new THREE.SpriteMaterial({{ map: tex, transparent: true, depthTest: false }}));
        spr.scale.set(3.25, 0.65, 1);
        return spr;
    }}

    /* ===========================================
       SCENE A: SLIDE 1 — 3D TUGU PAL PUTIH HERO ASSET
       =========================================== */
    const coverHost = document.getElementById('cover3dStage');
    const coverRenderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true, preserveDrawingBuffer: true }});
    coverRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    coverRenderer.setSize(coverHost.clientWidth || 520, coverHost.clientHeight || 310);
    coverRenderer.toneMapping = THREE.ACESFilmicToneMapping;
    coverRenderer.toneMappingExposure = 1.15;
    coverRenderer.shadowMap.enabled = true;
    coverRenderer.shadowMap.type = THREE.PCFShadowMap;
    coverHost.insertBefore(coverRenderer.domElement, coverHost.firstChild);

    const coverScene = new THREE.Scene();
    const coverCam = new THREE.PerspectiveCamera(34, (coverHost.clientWidth || 520) / (coverHost.clientHeight || 310), 0.1, 50);
    coverCam.position.set(3.95, 3.00, 4.45);
    coverCam.lookAt(0, 1.28, 0);

    const cKey = new THREE.DirectionalLight(0xfff2df, 2.4);
    cKey.position.set(4, 6, 4); cKey.castShadow = true; coverScene.add(cKey);
    const cFill = new THREE.DirectionalLight(0x8ecae6, 0.9);
    cFill.position.set(-4, 3, -2); coverScene.add(cFill);
    const cRim = new THREE.PointLight(0x14b8a6, 2.0, 10);
    cRim.position.set(-2, 1.4, 2.5); coverScene.add(cRim);
    coverScene.add(new THREE.HemisphereLight(0xdbeafe, 0x0f172a, 0.55));

    const tuguHero = buildTuguPalPutih(1.0);
    coverScene.add(tuguHero);

    // Damped hover-lean + drag-to-turn (per 3d-orbit-inspect-demo rules!)
    let coverDragging = false, coverLastX = 0, coverSpinVel = 0.32, coverLeanX = 0, coverLeanY = 0;
    coverRenderer.domElement.addEventListener('pointerdown', (e) => {{ coverDragging = true; coverLastX = e.clientX; }});
    window.addEventListener('pointerup', () => {{ coverDragging = false; }});
    coverRenderer.domElement.addEventListener('pointermove', (e) => {{
        const rect = coverRenderer.domElement.getBoundingClientRect();
        if (coverDragging) {{
            const dx = e.clientX - coverLastX;
            coverLastX = e.clientX;
            tuguHero.rotation.y += dx * 0.012;
            coverSpinVel = dx * 0.25;
        }} else {{
            const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
            const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
            coverLeanX = Math.max(-0.28, Math.min(0.28, nx * 0.28));
            coverLeanY = Math.max(-0.12, Math.min(0.12, ny * 0.12));
        }}
    }});
    coverRenderer.domElement.addEventListener('pointerleave', () => {{ coverLeanX = 0; coverLeanY = 0; }});

    /* ===========================================
       SCENE B: SLIDE 8 — 3D YOGYAKARTA DIORAMA & ROUTE SIMULATOR
       =========================================== */
    const simHost = document.getElementById('sim3dContainer');
    const simW = simHost.clientWidth || 1000;
    const simH = simHost.clientHeight || 720;
    const simRenderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true, preserveDrawingBuffer: true }});
    simRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    simRenderer.setSize(simW, simH);
    simRenderer.toneMapping = THREE.ACESFilmicToneMapping;
    simRenderer.toneMappingExposure = 1.15;
    simRenderer.shadowMap.enabled = true;
    simRenderer.shadowMap.type = THREE.PCFShadowMap;
    simHost.appendChild(simRenderer.domElement);

    const simScene = new THREE.Scene();
    simScene.background = new THREE.Color(0x091322);
    simScene.fog = new THREE.FogExp2(0x091322, 0.014);

    const simCam = new THREE.PerspectiveCamera(40, simW / simH, 0.1, 140);
    simCam.position.set(0, 19.2, 21.8);

    const controls = new OrbitControls(simCam, simRenderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.minDistance = 8;
    controls.maxDistance = 42;
    controls.maxPolarAngle = Math.PI * 0.45;
    controls.target.set(0, 0, 0.5);

    // 3-Point Studio Lighting for Yogyakarta Diorama
    const dKey = new THREE.DirectionalLight(0xfff4e0, 2.2);
    dKey.position.set(14, 24, 14);
    dKey.castShadow = true;
    dKey.shadow.mapSize.set(1024, 1024);
    dKey.shadow.camera.left = -16; dKey.shadow.camera.right = 16;
    dKey.shadow.camera.top = 16; dKey.shadow.camera.bottom = -16;
    simScene.add(dKey);
    const dFill = new THREE.DirectionalLight(0x7dd3fc, 0.85);
    dFill.position.set(-14, 12, -10); simScene.add(dFill);
    simScene.add(new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 0.6));

    // Coordinate mapper: SVG (0..1000, 0..820) -> 3D Board (-11..11, -9..9)
    const toWorld = (sx, sy, y = 0.08) => new THREE.Vector3(((sx / 1000) - 0.5) * 22, y, ((sy / 820) - 0.5) * 18);

    // Sculpted Architectural Map Plinth
    const boardSlab = new THREE.Mesh(
        new THREE.BoxGeometry(23.6, 0.55, 19.6),
        new THREE.MeshStandardMaterial({{ color: 0x0f1c30, roughness: 0.72, metalness: 0.18 }})
    );
    boardSlab.position.y = -0.28; boardSlab.receiveShadow = true; simScene.add(boardSlab);

    const trim = new THREE.Mesh(
        new THREE.BoxGeometry(23.9, 0.14, 19.9),
        new THREE.MeshStandardMaterial({{ color: 0xc26d2d, roughness: 0.35, metalness: 0.72 }})
    );
    trim.position.y = -0.52; simScene.add(trim);

    // Real OpenStreetMap Yogyakarta Roads in 3D (single batched LineSegments for 60 FPS!)
    function buildRoadLines(segArr, colorHex, opacity, y) {{
        const pos = new Float32Array(segArr.length * 6);
        let k = 0;
        for (const [x1, y1, x2, y2] of segArr) {{
            pos[k++] = ((x1 / 1000) - 0.5) * 22; pos[k++] = y; pos[k++] = ((y1 / 820) - 0.5) * 18;
            pos[k++] = ((x2 / 1000) - 0.5) * 22; pos[k++] = y; pos[k++] = ((y2 / 820) - 0.5) * 18;
        }}
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        return new THREE.LineSegments(geo, new THREE.LineBasicMaterial({{ color: colorHex, transparent: true, opacity }}));
    }}
    simScene.add(buildRoadLines(ROUTE_DATA.bg_two_way, 0x64748b, 0.45, 0.02));
    simScene.add(buildRoadLines(ROUTE_DATA.bg_one_way, 0xf59e0b, 0.65, 0.035));

    // Place all 10 Procedural 3D Landmarks + Pickable Hitboxes
    const landmarkGroup = new THREE.Group();
    const pickables = [];
    const animatedWheels = [];
    const nodeRings = [];

    ROUTE_DATA.destinations.forEach((d, idx) => {{
        const pos = toWorld(d.x, d.y, 0.02);
        const holder = new THREE.Group();
        holder.position.copy(pos);
        holder.userData = {{ dest: d, idx }};

        const model = buildLandmarkByCode(d.code);
        model.scale.multiplyScalar(0.88);
        holder.add(model);

        const fw = model.getObjectByName('ferrisWheel');
        if (fw) animatedWheels.push(fw);

        // Glowing base beacon ring
        const beacon = new THREE.Mesh(
            new THREE.RingGeometry(0.62, 0.78, 28),
            new THREE.MeshBasicMaterial({{ color: idx === 0 ? 0xf87171 : 0x14b8a6, side: THREE.DoubleSide, transparent: true, opacity: 0.75 }})
        );
        beacon.rotation.x = -Math.PI / 2; beacon.position.y = 0.03;
        holder.add(beacon);
        nodeRings.push(beacon);

        // Floating crisp label sprite (nudge V7 Malioboro slightly east so it clears V0 Tugu)
        const lbl = makeLabelSprite(d.code, d.short, idx === 0);
        const lx = d.code === 'V7' ? 1.45 : (d.code === 'V3' ? -0.95 : 0);
        lbl.position.set(lx, idx === 0 ? 2.25 : 1.72, 0);
        holder.add(lbl);

        // Invisible pick proxy cylinder for easy clicking
        const hitProxy = new THREE.Mesh(
            new THREE.CylinderGeometry(0.85, 0.85, 1.8, 12),
            new THREE.MeshBasicMaterial({{ visible: false }})
        );
        hitProxy.position.y = 0.9;
        hitProxy.userData = {{ dest: d, idx }};
        holder.add(hitProxy);
        pickables.push(hitProxy);

        landmarkGroup.add(holder);
    }});
    simScene.add(landmarkGroup);

    // 3D Route Container & Animated 3D Tourist Car
    const routeGroup = new THREE.Group();
    simScene.add(routeGroup);
    const car3D = buildTouristCar3D();
    car3D.scale.setScalar(1.48);
    car3D.position.copy(toWorld(ROUTE_DATA.destinations[0].x, ROUTE_DATA.destinations[0].y, 0.12));
    simScene.add(car3D);

    let active3DMode = 'iso';
    let current3DSegs = [];
    let current3DColor = '#0F766E';
    let activeSlideIdx = 0;

    function rebuild3DRoute(segments, hexColor) {{
        while (routeGroup.children.length) {{
            const ch = routeGroup.children.pop();
            ch.geometry?.dispose();
            ch.material?.dispose();
        }}
        current3DSegs = segments;
        current3DColor = hexColor;
        const col = new THREE.Color(hexColor);

        segments.forEach((seg) => {{
            const vecs = seg.pts.map(([x, y]) => toWorld(x, y, 0.14));
            if (vecs.length < 2) return;
            const curve = new THREE.CatmullRomCurve3(vecs);
            const tubeGeo = new THREE.TubeGeometry(curve, Math.min(80, vecs.length * 2), 0.095, 6, false);
            const tubeMat = new THREE.MeshStandardMaterial({{
                color: col, emissive: col, emissiveIntensity: 0.55, roughness: 0.3, transparent: true, opacity: 0.88
            }});
            const mesh = new THREE.Mesh(tubeGeo, tubeMat);
            routeGroup.add(mesh);
        }});
    }}

    // Raycaster Click-to-Inspect Landmarks
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    let downX = 0, downY = 0;
    simRenderer.domElement.addEventListener('pointerdown', (e) => {{ downX = e.clientX; downY = e.clientY; }});
    simRenderer.domElement.addEventListener('pointerup', (e) => {{
        if (Math.hypot(e.clientX - downX, e.clientY - downY) > 6) return;
        const rect = simRenderer.domElement.getBoundingClientRect();
        pointer.set(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
        raycaster.setFromCamera(pointer, simCam);
        const hits = raycaster.intersectObjects(pickables, false);
        if (hits.length > 0) {{
            const d = hits[0].object.userData.dest;
            document.getElementById('sim3dTooltip').innerHTML =
                `<strong>${{d.code}} · ${{d.name}}</strong> (${{d.category}} · ★ ${{d.rating.toFixed(1)}}) · Klik skenario untuk bandingkan rute!`;
        }}
    }});

    // Camera Presets
    document.querySelectorAll('#cam3dControls [data-cam]').forEach((btn) => {{
        btn.addEventListener('click', () => {{
            active3DMode = btn.dataset.cam;
            document.querySelectorAll('#cam3dControls [data-cam]').forEach((b) => b.classList.toggle('active', b === btn));
            if (active3DMode === 'iso') {{
                simCam.position.set(0, 19.2, 21.8);
                controls.target.set(0, 0, 0.5);
            }} else if (active3DMode === 'top') {{
                simCam.position.set(0, 28.5, 0.8);
                controls.target.set(0, 0, 0.4);
            }}
        }});
    }});

    // Expose bridge for 2D simulator controller
    window.jogja3D = {{
        setActiveSlide(idx) {{
            activeSlideIdx = idx;
            if (idx === 0) {{
                coverRenderer.setSize(coverHost.clientWidth || 520, coverHost.clientHeight || 310);
                coverCam.aspect = (coverHost.clientWidth || 520) / (coverHost.clientHeight || 310);
                coverCam.updateProjectionMatrix();
            }} else if (idx === 7) {{
                const w = simHost.clientWidth || 1000, h = simHost.clientHeight || 720;
                simRenderer.setSize(w, h);
                simCam.aspect = w / h;
                simCam.updateProjectionMatrix();
            }}
        }},
        setScenario(key, segments, color) {{
            rebuild3DRoute(segments, color);
        }},
        updateVehicle(vx, vy, nx, ny) {{
            const p = toWorld(vx, vy, 0.16);
            const pNext = toWorld(nx, ny, 0.16);
            car3D.position.copy(p);
            if (p.distanceTo(pNext) > 0.005) car3D.lookAt(pNext);
            if (active3DMode === 'follow') {{
                controls.target.lerp(p, 0.12);
                simCam.position.lerp(new THREE.Vector3(p.x + 4.5, 7.5, p.z + 6.5), 0.06);
            }}
        }},
    }};

    // Initialize Slide 8 3D route with initial scenario & sync current active slide
    if (window.routeSim && window.routeSim.segments) {{
        const sc0 = ROUTE_DATA.scenarios[window.routeSim.activeKey];
        rebuild3DRoute(window.routeSim.segments, sc0.color);
    }}
    if (window.deck) window.jogja3D.setActiveSlide(window.deck.current);

    // Unified Frame-Rate-Independent Animation Loop (renders ONLY active slide's WebGL canvas!)
    const timer = new THREE.Timer();
    timer.connect(document);

    function animate() {{
        timer.update();
        const dt = Math.min(0.05, timer.getDelta());
        const elapsed = timer.getElapsed();

        if (activeSlideIdx === 0) {{
            if (!coverDragging) {{
                coverSpinVel += (0.34 - coverSpinVel) * Math.min(1, dt * 2.5);
                tuguHero.rotation.y += coverSpinVel * dt;
            }}
            coverCam.position.x += (3.95 + coverLeanX * 3.5 - coverCam.position.x) * Math.min(1, dt * 4.5);
            coverCam.position.y += (3.00 - coverLeanY * 2.0 - coverCam.position.y) * Math.min(1, dt * 4.5);
            coverCam.lookAt(0, 1.28, 0);
            coverRenderer.render(coverScene, coverCam);
        }} else if (activeSlideIdx === 7 && document.getElementById('sim3dContainer').style.display !== 'none') {{
            animatedWheels.forEach((w) => {{ w.rotation.z += dt * 0.7; }});
            nodeRings.forEach((r, i) => {{
                const s = 1 + 0.12 * Math.sin(elapsed * 2.8 + i * 0.7);
                r.scale.set(s, s, 1);
            }});
            controls.update(dt);
            simRenderer.render(simScene, simCam);
        }}
        requestAnimationFrame(animate);
    }}
    requestAnimationFrame(animate);
    window.setSimViewMode('3d');
}} catch (err) {{
    console.warn('Mode 3D Three.js tidak tersedia (offline/WebGL), beralih ke Peta 2D:', err);
    document.getElementById('cover3dStage').innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#5eead4;font-family:JetBrains Mono;font-size:14px;">V0 · Tugu Pal Putih (Mode Offline)</div>';
    window.setSimViewMode('2d');
}}
</script>
</body>
</html>
'''

    out_html = os.path.join(OUTPUT_DIR, "Presentasi_Interaktif_Wisata_Jogja.html")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"SAVED INTERACTIVE HTML -> {out_html} ({os.path.getsize(out_html)/1024:.1f} KB)")


if __name__ == "__main__":
    build_html()
