"""
Generator Slide Presentasi Akademik (.pptx -> .pdf) untuk Pengumpulan Dosen
Mengikuti prinsip skill `academic-pptx` & `pptx`:
  - Action Titles pada seluruh slide konten (lolos Ghost Deck Test)
  - Desain komunikasi-utama (latar putih bersih, tanpa garis dekoratif/edge stripe)
  - Tipografi aman Microsoft Office & LibreOffice (Calibri + Courier New)
  - Sitasi sumber langsung pada setiap slide data/grafik
  - Berakhir pada slide Kesimpulan & Referensi (tetap tampil saat sesi Q&A)

Output: output/Presentasi_UAS_Teori_Graf_Wisata_Jogja.pptx
"""

import json
import os
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# =============================================================================
# IDENTITAS KELOMPOK (UBAH SESUAI DATA KELOMPOK ANDA)
# =============================================================================
GROUP_INFO = {
    "kelompok": "Tim Penyusun",
    "kelas": "TI J 2025 · Semester 3",
    "matkul": "Teori Graf dan Aplikasinya (TIN 6227)",
    "institusi": "Program Studi Teknologi Informasi · Universitas Negeri Yogyakarta",
    "tanggal": "14 Desember 2026",
    "anggota": [
        ("Labib Nur Hidayat", "25051130044"),
        ("Roihan Anwar", "25051130047"),
        ("Rafif Athallah Pratama", "25051130055"),
        ("Hanu Hermawan", "25051130083"),
    ],
}

# Palet Akademik Minimalis (maks. 3 warna fungsional + 1 warna alert untuk kontras data)
C_NAVY = RGBColor(0x1B, 0x2A, 0x4A)       # Primary (judul, header tabel, cover)
C_NAVY_DEEP = RGBColor(0x11, 0x1D, 0x35)  # Cover panel
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)       # Accent (hasil optimal, sorotan utama)
C_TEAL_TINT = RGBColor(0xEE, 0xFA, 0xF8)  # Subtle tint container optimal
C_CORAL = RGBColor(0xC8, 0x1E, 0x1E)      # Alert/contrast (rute naif & asimetri)
C_CORAL_TINT = RGBColor(0xFE, 0xF2, 0xF2) # Subtle tint alert
C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)       # Secondary data accent (Skenario B)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)       # Body text gelap kontras tinggi
C_MUTED = RGBColor(0x5B, 0x67, 0x79)      # Sitasi & label sekunder
C_CARD = RGBColor(0xF5, 0xF7, 0xFA)       # Subtle off-white card tint (tanpa edge stripe)
C_BORDER = RGBColor(0xDC, 0xE3, 0xEC)     # Garis tepi halus
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_AMBER = RGBColor(0xB4, 0x53, 0x09)
C_AMBER_TINT = RGBColor(0xFF, 0xFB, 0xEB)

# Safe-list Office font (100% akurat di PowerPoint & LibreOffice)
FONT_MAIN = "Calibri"
FONT_MONO = "Courier New"


def set_slide_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_box(slide, left, top, width, height, fill_color, border_color=None, border_pt=0.75, rounded=True):
    shp_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shp_type, left, top, width, height)
    if rounded:
        shp.adjustments[0] = 0.05
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_text(slide, left, top, width, height, text="", font_size=14, bold=False, color=C_TEXT,
             align=PP_ALIGN.LEFT, font_name=FONT_MAIN, anchor=MSO_ANCHOR.TOP, italic=False):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, font_size=14.5, color=C_TEXT, space_after=8):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        r_b = p.add_run()
        r_b.text = "•  "
        r_b.font.name = FONT_MAIN
        r_b.font.size = Pt(font_size)
        r_b.font.bold = True
        r_b.font.color.rgb = C_TEAL
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = lead
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = C_NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = color
        else:
            r1 = p.add_run()
            r1.text = item
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = color
    return tb


def add_academic_frame(slide, section: str, action_title: str, citation: str, slide_num: int, total_slides: int):
    """Header & footer akademik bersih: latar putih murni, tanpa garis bawah judul / color bar."""
    set_slide_bg(slide, C_WHITE)
    add_text(slide, Inches(0.55), Inches(0.28), Inches(11.0), Inches(0.28),
             section.upper(), font_size=10.5, bold=True, color=C_TEAL)
    add_text(slide, Inches(0.55), Inches(0.54), Inches(12.23), Inches(0.74),
             action_title, font_size=22.5, bold=True, color=C_NAVY)
    # Sitasi & nomor halaman bersih di bawah (margin >= 0.5")
    add_text(slide, Inches(0.55), Inches(7.06), Inches(10.8), Inches(0.28),
             citation, font_size=10, color=C_MUTED, italic=True)
    add_text(slide, Inches(11.75), Inches(7.06), Inches(1.03), Inches(0.28),
             f"{slide_num} / {total_slides}", font_size=10.5, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)


def add_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def add_stat_block(slide, left, top, width, height, number: str, heading: str, detail: str,
                   tint=C_CARD, accent=C_TEAL):
    """Blok KPI minimalis tanpa garis pinggir dekoratif (menggunakan subtle tint fill)."""
    add_box(slide, left, top, width, height, tint, border_color=C_BORDER, border_pt=0.75, rounded=True)
    add_text(slide, left + Inches(0.20), top + Inches(0.12), width - Inches(0.40), Inches(0.46),
             number, font_size=24, bold=True, color=accent)
    add_text(slide, left + Inches(0.20), top + Inches(0.58), width - Inches(0.40), Inches(0.30),
             heading, font_size=12.5, bold=True, color=C_NAVY)
    add_text(slide, left + Inches(0.20), top + Inches(0.88), width - Inches(0.40), height - Inches(0.96),
             detail, font_size=11, color=C_MUTED)


def style_cell(cell, text, font_size=10.5, bold=False, color=C_TEXT, fill_color=None, align=PP_ALIGN.LEFT):
    if fill_color is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill_color
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = str(text)
    r.font.name = FONT_MAIN
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color


def add_picture_fit(slide, img_path, box_left, box_top, box_w, box_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = box_w / box_h
    if ratio > box_ratio:
        w, h = box_w, box_w / ratio
        left, top = box_left, box_top + (box_h - h) / 2.0
    else:
        h, w = box_h, box_h * ratio
        top, left = box_top, box_left + (box_w - w) / 2.0
    return slide.shapes.add_picture(img_path, int(left), int(top), width=int(w), height=int(h))


def build_presentation():
    with open(os.path.join(OUTPUT_DIR, "hasil_analisis.json"), encoding="utf-8") as f:
        data = json.load(f)

    osm = data["osm_stats"]
    dests = data["destinations"]
    res = data["results"]
    naive = res["naive_rating"]
    nn = res["nn_distance"]
    opt_d = res["tsp_exact_distance"]
    opt_t = res["tsp_exact_time"]
    rev = res["tsp_reverse_direction"]
    asym_top = data["top_asymmetric_pairs"]

    save_dist_km = naive["dist_km"] - opt_d["dist_km"]
    save_dist_pct = (1.0 - opt_d["dist_km"] / naive["dist_km"]) * 100.0
    save_time_b_pct = (1.0 - opt_t["time_min"] / naive["time_min"]) * 100.0
    speedup_bf = opt_d["bruteforce_ms"] / opt_d["runtime_ms"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total_slides = 13

    # =========================================================================
    # SLIDE 1: COVER (DARK NAVY ACADEMIC TITLE SLIDE)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, C_NAVY)
    add_box(s, Inches(8.60), Inches(0.50), Inches(4.20), Inches(6.50), C_NAVY_DEEP, rounded=True)

    add_text(s, Inches(0.65), Inches(0.72), Inches(7.6), Inches(0.36),
             f"FINAL PROJECT UAS · {GROUP_INFO['matkul']}", font_size=12, bold=True, color=RGBColor(0x5E, 0xEA, 0xD4))
    add_text(s, Inches(0.65), Inches(1.28), Inches(7.6), Inches(1.80),
             "Optimasi Rute Wisata Sehari\n(One-Day Trip) Kota Yogyakarta",
             font_size=34, bold=True, color=C_WHITE)
    add_text(s, Inches(0.65), Inches(3.26), Inches(7.5), Inches(1.05),
             "Pemodelan Graf Berarah Berbobot pada Jaringan Jalan OpenStreetMap\nMenggunakan Algoritma Dijkstra dan Travelling Salesperson Problem (TSP)",
             font_size=16, color=RGBColor(0xCB, 0xD5, 0xE1))

    # 3 ringkasan metrik kunci (tanpa dekorasi berlebih)
    cover_stats = [
        (f"{osm['lscc_nodes']:,}", "Simpul Jalan OSM"),
        (f"-{save_dist_pct:.1f}%", "Hemat Jarak & BBM"),
        (f"-{save_time_b_pct:.1f}%", "Hemat Waktu Tempuh"),
    ]
    for idx, (val, lbl) in enumerate(cover_stats):
        sx = Inches(0.65 + idx * 2.52)
        add_box(s, sx, Inches(4.55), Inches(2.32), Inches(1.16), C_NAVY_DEEP, rounded=True)
        add_text(s, sx + Inches(0.18), Inches(4.65), Inches(1.96), Inches(0.52),
                 val, font_size=26, bold=True, color=RGBColor(0x5E, 0xEA, 0xD4) if idx == 0 else RGBColor(0xFB, 0xBF, 0x24))
        add_text(s, sx + Inches(0.18), Inches(5.22), Inches(1.96), Inches(0.36),
                 lbl, font_size=11.5, color=RGBColor(0xE2, 0xE8, 0xF0))

    add_text(s, Inches(0.65), Inches(6.25), Inches(7.6), Inches(0.75),
             f"{GROUP_INFO['institusi']}\n{GROUP_INFO['kelas']} · {GROUP_INFO['tanggal']}",
             font_size=12, color=RGBColor(0x94, 0xA3, 0xB8))

    # Panel Identitas Kelompok (kanan)
    add_text(s, Inches(8.92), Inches(0.82), Inches(3.56), Inches(0.42),
             GROUP_INFO["kelompok"], font_size=20, bold=True, color=RGBColor(0xFB, 0xBF, 0x24))
    add_text(s, Inches(8.92), Inches(1.28), Inches(3.56), Inches(0.30),
             "ANGGOTA KELOMPOK", font_size=11, bold=True, color=RGBColor(0x94, 0xA3, 0xB8))

    for idx, (nama, nim) in enumerate(GROUP_INFO["anggota"]):
        cy = Inches(1.78 + idx * 1.18)
        add_box(s, Inches(8.92), cy, Inches(3.56), Inches(0.96), C_NAVY, rounded=True)
        add_text(s, Inches(9.12), cy + Inches(0.12), Inches(3.16), Inches(0.38),
                 nama, font_size=14, bold=True, color=C_WHITE)
        add_text(s, Inches(9.12), cy + Inches(0.50), Inches(3.16), Inches(0.32),
                 nim, font_size=12, color=RGBColor(0x5E, 0xEA, 0xD4), font_name=FONT_MONO)

    add_notes(s, (
        "Selamat pagi Bapak/Ibu Dosen dan rekan-rekan TI J 2025. Kami mempresentasikan Final Project UAS "
        "Teori Graf dan Aplikasinya tentang Optimasi Rute Wisata Sehari Kota Yogyakarta menggunakan Algoritma "
        "Dijkstra dan Asymmetric TSP pada jaringan jalan nyata OpenStreetMap."
    ))

    # =========================================================================
    # SLIDE 2: PERMASALAHAN & TUJUAN (ACTION TITLE)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "1 · Latar Belakang & Permasalahan",
        "Penyusunan rute secara naif memicu perjalanan bolak-balik dan penalti jalan satu arah di Yogyakarta",
        "Konteks studi kasus: Wisatawan one-day trip memulai dan mengakhiri perjalanan di Tugu Pal Putih (V0)",
        2, total_slides,
    )

    problems = [
        ("01 · Urutan Berdasarkan Popularitas Bersifat Tidak Efisien", C_CORAL_TINT, C_CORAL,
         "Wisatawan cenderung menyusun jadwal dari rating tertinggi tanpa memperhitungkan posisi geografis, sehingga lintasan saling bersilangan antar-penjuru kota."),
        ("02 · Dilema Jarak Tempuh (BBM) vs Waktu Perjalanan", C_AMBER_TINT, C_AMBER,
         "Rute jarak terpendek kerap melewati jalan permukiman yang lambat, sedangkan jalan arteri dan Ring Road lebih cepat meski jaraknya sedikit lebih panjang."),
        ("03 · Pengaruh Nyata Jalan Satu Arah di Pusat Kota", C_TEAL_TINT, C_TEAL,
         "Koridor Malioboro–Keraton–Mataram didominasi ruas satu arah sehingga jarak pergi A→B sering jauh berbeda dari jarak pulang B→A."),
    ]
    for idx, (head, tint, col, desc) in enumerate(problems):
        cy = Inches(1.42 + idx * 1.78)
        add_box(s, Inches(0.55), cy, Inches(7.35), Inches(1.56), tint, border_color=C_BORDER, rounded=True)
        add_text(s, Inches(0.80), cy + Inches(0.16), Inches(6.85), Inches(0.36), head, font_size=15, bold=True, color=col)
        add_text(s, Inches(0.80), cy + Inches(0.56), Inches(6.85), Inches(0.88), desc, font_size=13.5, color=C_TEXT)

    # Panel Tujuan Analisis (kanan)
    add_box(s, Inches(8.22), Inches(1.42), Inches(4.56), Inches(5.12), C_NAVY, rounded=True)
    add_text(s, Inches(8.52), Inches(1.66), Inches(3.96), Inches(0.40),
             "Tujuan Analisis", font_size=18, bold=True, color=RGBColor(0x5E, 0xEA, 0xD4))
    goals = [
        ("1. Pemodelan Graf Nyata: ", "Membangun graf berarah berbobot dari jaringan jalan OpenStreetMap Yogyakarta."),
        ("2. Matriks Dijkstra Eksak: ", "Menghitung jarak & waktu terpendek antar 10 destinasi ikonik secara asimetris."),
        ("3. Rute Keliling Optimal: ", "Mencari Sirkuit Hamilton minimum dari V0 kembali ke V0 via TSP Held-Karp."),
        ("4. Evaluasi Multi-Skenario: ", "Membandingkan Naif Rating, Nearest Neighbor, TSP Hemat BBM, dan TSP Tercepat."),
    ]
    tb = s.shapes.add_textbox(Inches(8.50), Inches(2.22), Inches(4.00), Inches(4.10))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (lead, body) in enumerate(goals):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        p.line_spacing = 1.2
        r1 = p.add_run()
        r1.text = lead
        r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = FONT_MAIN, Pt(13.5), True, RGBColor(0xFB, 0xBF, 0x24)
        r2 = p.add_run()
        r2.text = body
        r2.font.name, r2.font.size, r2.font.color.rgb = FONT_MAIN, Pt(13.5), C_WHITE

    add_notes(s, (
        "Permasalahan rute wisata sehari di Yogyakarta sangat nyata: wisatawan sering memilih urutan dari "
        "rating tertinggi sehingga bolak-balik, menghadapi dilema BBM vs waktu, serta terkena putaran jalan satu arah."
    ))

    # =========================================================================
    # SLIDE 3: SUMBER DATA PUBLIK & 10 DESTINASI
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "2 · Sumber Data Publik",
        f"Analisis memadukan 10 destinasi ikonik Kaggle dengan {osm['lscc_nodes']:,} simpul jalan nyata OpenStreetMap",
        "Sumber: Kaggle Indonesia Tourism Destination (aprabowo); OpenStreetMap Overpass API (Lisensi ODbL, 2026)",
        3, total_slides,
    )

    add_box(s, Inches(0.55), Inches(1.38), Inches(6.00), Inches(1.22), C_TEAL_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(0.75), Inches(1.46), Inches(5.60), Inches(0.32),
             "Dataset 1 · Indonesia Tourism Destination (Kaggle)", font_size=13.5, bold=True, color=C_TEAL)
    add_text(s, Inches(0.75), Inches(1.80), Inches(5.60), Inches(0.74),
             "File tourism_with_id.csv (437 destinasi RI; 126 di Yogyakarta). Dipilih 10 destinasi ikonik representatif tersebar di seluruh penjuru kota.",
             font_size=11.5, color=C_TEXT)

    add_box(s, Inches(6.78), Inches(1.38), Inches(6.00), Inches(1.22), C_CARD, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(6.98), Inches(1.46), Inches(5.60), Inches(0.32),
             "Dataset 2 · Jaringan Jalan Kota Yogyakarta (OpenStreetMap)", font_size=13.5, bold=True, color=C_NAVY)
    add_text(s, Inches(6.98), Inches(1.80), Inches(5.60), Inches(0.74),
             f"Diekstrak via Overpass API: {osm['total_ways']:,} ruas jalan ({osm['oneway_ways']:,} satu arah). LSCC aktif: {osm['lscc_nodes']:,} simpul & {osm['lscc_edges']:,} sisi berarah.",
             font_size=11.5, color=C_TEXT)

    tbl = s.shapes.add_table(len(dests) + 1, 7, Inches(0.55), Inches(2.76), Inches(12.23), Inches(4.12)).table
    for i, w in enumerate([Inches(0.72), Inches(0.88), Inches(3.25), Inches(1.75), Inches(0.95), Inches(2.68), Inches(2.00)]):
        tbl.columns[i].width = w
    for j, h in enumerate(["Kode", "Place ID", "Nama Destinasi Wisata", "Kategori", "Rating", "Koordinat (Lat, Lon)", "Peran / Snap OSM"]):
        style_cell(tbl.cell(0, j), h, font_size=11, bold=True, color=C_WHITE, fill_color=C_NAVY,
                   align=PP_ALIGN.CENTER if j in (0, 1, 4) else PP_ALIGN.LEFT)
    for i, d in enumerate(dests, 1):
        bg = C_CORAL_TINT if i == 1 else (C_WHITE if i % 2 == 1 else C_CARD)
        role = f"Start/Finish ({d['snap_dist_m']} m)" if i == 1 else f"Tujuan ({d['snap_dist_m']} m)"
        for j, v in enumerate([d["code"], str(d["place_id"]), d["name"], d["category"],
                               f"{d['rating']:.1f}", f"{d['lat']:.5f}, {d['lon']:.5f}", role]):
            style_cell(tbl.cell(i, j), v, font_size=10.5, bold=(j == 0 or i == 1),
                       color=C_CORAL if (i == 1 and j in (0, 6)) else C_TEXT, fill_color=bg,
                       align=PP_ALIGN.CENTER if j in (0, 1, 4) else PP_ALIGN.LEFT)

    add_notes(s, (
        "Seluruh data berasal dari 2 dataset publik yang dapat diverifikasi langsung melalui link pada lampiran. "
        "V0 (Tugu Pal Putih) ditetapkan sebagai titik awal/akhir, sedangkan V1-V9 diurutkan objektif mengikuti Place_Id Kaggle."
    ))

    # =========================================================================
    # SLIDE 4: PEMODELAN GRAF DUA LAPIS (FIGURE LEFT OR RIGHT + CLEAN TEXT)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "3 · Pemodelan Teori Graf",
        "Pemodelan graf dua lapis mengubah jaringan jalan satu arah menjadi graf wisata lengkap asimetris",
        "Sumber peta: OpenStreetMap Yogyakarta (6.471 sisi satu arah berwarna oranye pada LSCC); koordinat POI Kaggle",
        4, total_slides,
    )

    # Figur di kiri (pola academic-pptx: exhibit on left, interpretation on right!)
    add_picture_fit(s, os.path.join(OUTPUT_DIR, "fig1_peta_jaringan_osm.png"),
                    Inches(0.55), Inches(1.38), Inches(6.75), Inches(5.50))

    add_box(s, Inches(7.52), Inches(1.38), Inches(5.26), Inches(2.62), C_CARD, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(7.74), Inches(1.50), Inches(4.82), Inches(0.34),
             "Lapis 1 · Graf Jaringan Jalan G_jalan = (V, E, w)", font_size=14, bold=True, color=C_NAVY)
    add_bullets(s, Inches(7.72), Inches(1.88), Inches(4.86), Inches(2.04), [
        ("Simpul & Sisi: ", f"{osm['lscc_nodes']:,} simpul jalan dan {osm['lscc_edges']:,} sisi berarah ({osm['oneway_edges_lscc']:,} satu arah)."),
        ("Bobot Ganda: ", "Jarak Haversine (meter) & estimasi waktu per kelas jalan (16–48 km/jam)."),
        ("Konektivitas: ", "Diambil Largest Strongly Connected Component (LSCC) agar seluruh simpul saling terjangkau."),
    ], font_size=12.5, space_after=6)

    add_box(s, Inches(7.52), Inches(4.18), Inches(5.26), Inches(2.68), C_TEAL_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(7.74), Inches(4.30), Inches(4.82), Inches(0.34),
             "Lapis 2 · Graf Wisata Lengkap G_wisata = (V', E', W)", font_size=14, bold=True, color=C_TEAL)
    add_bullets(s, Inches(7.72), Inches(4.68), Inches(4.86), Inches(2.10), [
        ("Simpul (V'): ", "10 destinasi wisata hasil snapping ke simpul jalan LSCC terdekat."),
        ("Sisi Berarah (E'): ", "Graf lengkap berarah 10 × 9 = 90 sisi berarah."),
        ("Matriks Bobot (W): ", "Matriks jarak/waktu 10×10 asimetris (w(i,j) ≠ w(j,i)) hasil Algoritma Dijkstra."),
    ], font_size=12.5, space_after=6)

    add_notes(s, (
        "Pemodelan dilakukan dalam dua lapis agar akurat: lapis pertama mempertahankan topologi jalan nyata "
        "termasuk 6.471 segmen satu arah (oranye); lapis kedua memadatkannya menjadi graf lengkap 10 destinasi "
        "berbobot asimetris sebagai input TSP."
    ))

    # =========================================================================
    # SLIDE 5: METODE TEORI GRAF & PERBANDINGAN KOMPLEKSITAS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "3 · Konsep & Metode Teori Graf",
        f"Integrasi Dijkstra dan Held-Karp DP menyelesaikan rute optimal global {speedup_bf:.0f}× lebih cepat dari brute-force",
        "Referensi teori: Munir (2005); Rosen (2003); Held & Karp (1962) · Benchmark pada mesin lokal (Python 3.11, N=10)",
        5, total_slides,
    )

    add_box(s, Inches(0.55), Inches(1.38), Inches(5.96), Inches(2.26), C_CARD, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(0.76), Inches(1.50), Inches(5.54), Inches(0.36),
             "Tahap 1 · Algoritma Dijkstra (Shortest Path)", font_size=14.5, bold=True, color=C_NAVY)
    add_bullets(s, Inches(0.74), Inches(1.90), Inches(5.58), Inches(1.66), [
        ("Fungsi: ", "Mencari lintasan terpendek antar dua titik (u → v) pada bobot non-negatif."),
        ("Alasan Pemilihan: ", "Bobot jarak & waktu > 0; Min-Heap menghasilkan kompleksitas optimal O((|V|+|E|) log |V|)."),
    ], font_size=13, space_after=8)

    add_box(s, Inches(6.82), Inches(1.38), Inches(5.96), Inches(2.26), C_TEAL_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(7.03), Inches(1.50), Inches(5.54), Inches(0.36),
             "Tahap 2 · Asymmetric TSP (Sirkuit Hamilton Minimum)", font_size=14.5, bold=True, color=C_TEAL)
    add_bullets(s, Inches(7.01), Inches(1.90), Inches(5.58), Inches(1.66), [
        ("Fungsi: ", "Menentukan urutan kunjungan seluruh 10 destinasi tepat 1× lalu kembali ke V0 (bukan tugas Dijkstra)."),
        ("Alasan Held-Karp DP: ", "Menjamin solusi optimal global jauh lebih cepat dibanding enumerasi permutasi (n−1)!."),
    ], font_size=13, space_after=8)

    tbl = s.shapes.add_table(5, 5, Inches(0.55), Inches(3.92), Inches(12.23), Inches(2.86)).table
    for i, w in enumerate([Inches(2.75), Inches(2.05), Inches(2.25), Inches(1.65), Inches(3.53)]):
        tbl.columns[i].width = w
    for j, h in enumerate(["Algoritma", "Masalah Graf", "Kompleksitas Waktu", "Optimal Global?", "Hasil Benchmark (N=10)"]):
        style_cell(tbl.cell(0, j), h, font_size=11, bold=True, color=C_WHITE, fill_color=C_NAVY,
                   align=PP_ALIGN.CENTER if j in (2, 3) else PP_ALIGN.LEFT)

    algo_rows = [
        ("Dijkstra (Binary Heap)", "Shortest Path (u → v)", "O((|V|+|E|) log |V|)", "Ya (w ≥ 0)", "90 pasang jarak+waktu selesai ~14 dtk"),
        ("TSP Nearest Neighbor", "Sirkuit Hamilton", "O(n²)", "Tidak (Greedy)", f"{nn['runtime_ms']:.3f} ms · jarak {nn['dist_km']:.2f} km (gap +8,0%)"),
        ("TSP Held-Karp DP (Pilihan)", "Sirkuit Hamilton (ATSP)", "O(n² · 2ⁿ)", "Ya (Eksak)", f"{opt_d['runtime_ms']:.2f} ms · jarak {opt_d['dist_km']:.2f} km (OPTIMAL)"),
        ("TSP Brute-Force Permutasi", "Sirkuit Hamilton", "O((n − 1)!)", "Ya (Eksak)", f"{opt_d['bruteforce_ms']:.1f} ms ({speedup_bf:.0f}× lebih lambat; 362.880 rute)"),
    ]
    for i, row in enumerate(algo_rows, 1):
        bg = C_TEAL_TINT if i == 3 else (C_WHITE if i % 2 == 1 else C_CARD)
        for j, val in enumerate(row):
            style_cell(tbl.cell(i, j), val, font_size=11, bold=(i == 3 or j == 0),
                       color=C_TEAL if i == 3 else C_TEXT, fill_color=bg,
                       align=PP_ALIGN.CENTER if j in (2, 3) else PP_ALIGN.LEFT)

    add_notes(s, (
        "Kita memisahkan tegas peran Dijkstra untuk shortest path antar dua titik dan Asymmetric TSP untuk "
        "Sirkuit Hamilton berbobot minimum. Benchmark pada N=10 membuktikan Held-Karp optimal global dan "
        f"{speedup_bf:.0f} kali lebih cepat dari brute-force permutasi."
    ))

    # =========================================================================
    # SLIDE 6: LANGKAH PENYELESAIAN & IMPLEMENTASI PYTHON
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "4 · Langkah Penyelesaian & Perangkat Lunak",
        "Pipeline Python + NetworkX memvalidasi perhitungan Dijkstra dan TSP secara eksak dan terotomatisasi",
        "Perangkat lunak: Python 3.11, NetworkX, NumPy, Matplotlib · Berkas kode: analisis_rute_wisata_jogja.py",
        6, total_slides,
    )

    steps = [
        ("1 · Akuisisi Data", "Unduh CSV Kaggle & JSON jalan OSM Yogyakarta."),
        ("2 · Graf & LSCC", "Bangun DiGraph berbobot ganda & snap 10 titik."),
        ("3 · Dijkstra 90×", "Hitung semua pasang (u,v) + cek NetworkX."),
        ("4 · TSP Held-Karp", "Selesaikan Skenario BBM, Waktu, NN & Naif."),
        ("5 · Visualisasi", "Render peta OSM, matriks, graf & grafik 300 DPI."),
    ]
    for idx, (st_h, st_d) in enumerate(steps):
        sx = Inches(0.55 + idx * 2.50)
        bg = C_TEAL_TINT if idx in (2, 3) else C_CARD
        add_box(s, sx, Inches(1.40), Inches(2.24), Inches(1.36), bg, border_color=C_BORDER, rounded=True)
        add_text(s, sx + Inches(0.14), Inches(1.52), Inches(1.96), Inches(0.32),
                 st_h, font_size=12, bold=True, color=C_TEAL if idx in (2, 3) else C_NAVY)
        add_text(s, sx + Inches(0.14), Inches(1.88), Inches(1.96), Inches(0.78),
                 st_d, font_size=11, color=C_TEXT)
        if idx < 4:
            add_text(s, sx + Inches(2.24), Inches(1.88), Inches(0.26), Inches(0.36),
                     "→", font_size=16, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # Blok kode bersih (kiri)
    add_box(s, Inches(0.55), Inches(3.00), Inches(7.35), Inches(3.86), C_NAVY_DEEP, rounded=True)
    add_text(s, Inches(0.76), Inches(3.12), Inches(6.90), Inches(0.30),
             "Inti Implementasi · analisis_rute_wisata_jogja.py", font_size=11, bold=True, color=RGBColor(0x5E, 0xEA, 0xD4), font_name=FONT_MONO)
    snippet = (
        "def dijkstra_shortest_path(G, source, target, weight='distance_m'):\n"
        "    dist, prev, pq, visited = {source: 0.0}, {}, [(0.0, source)], set()\n"
        "    while pq:\n"
        "        cur_d, u = heapq.heappop(pq)\n"
        "        if u in visited: continue\n"
        "        visited.add(u)\n"
        "        if u == target: break\n"
        "        for v, data in G[u].items():\n"
        "            nd = cur_d + data[weight]\n"
        "            if nd < dist.get(v, float('inf')):\n"
        "                dist[v], prev[v] = nd, u\n"
        "                heapq.heappush(pq, (nd, v))\n"
        "    return dist[target], reconstruct_path(prev, target)\n\n"
        "# Verifikasi 100% identik dengan NetworkX & Held-Karp DP\n"
        "assert abs(d_m - nx.dijkstra_path_length(G, src, dst, 'distance_m')) < 1e-6\n"
        "tour_opt, total_km = tsp_held_karp_exact(dist_matrix_km, start=0)"
    )
    add_text(s, Inches(0.76), Inches(3.48), Inches(6.95), Inches(3.26),
             snippet, font_size=9.8, color=RGBColor(0xE2, 0xE8, 0xF0), font_name=FONT_MONO)

    # Box Validasi (kanan)
    add_box(s, Inches(8.14), Inches(3.00), Inches(4.64), Inches(3.86), C_CARD, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(8.36), Inches(3.16), Inches(4.20), Inches(0.36),
             "Perangkat Lunak & Validasi Ganda", font_size=14.5, bold=True, color=C_NAVY)
    add_bullets(s, Inches(8.34), Inches(3.60), Inches(4.24), Inches(3.10), [
        ("NetworkX & NumPy: ", "Konstruksi DiGraph, ekstraksi LSCC, dan komputasi matriks asimetris 10×10."),
        ("Validasi Dijkstra: ", "Seluruh 90 pasang jarak & waktu terverifikasi 100% cocok (error < 10⁻⁶) dengan NetworkX."),
        ("Validasi TSP: ", "Solusi Held-Karp DP terbukti 100% identik dengan Brute-Force 362.880 permutasi."),
        ("Visualisasi: ", "Matplotlib 300 DPI + versi HTML interaktif untuk simulasi rute langsung."),
    ], font_size=12.5, space_after=10)

    add_notes(s, (
        "Algoritma inti ditulis eksplisit agar transparan dan tervalidasi otomatis terhadap NetworkX serta Brute-Force."
    ))

    # =========================================================================
    # SLIDE 7: HASIL TAHAP 1 — MATRIKS JARAK & ASIMETRI
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "5 · Hasil Tahap 1 — Algoritma Dijkstra",
        "Rekayasa jalan satu arah menyebabkan 35 dari 45 pasangan destinasi bersifat asimetris hingga 1,52 km",
        "Sumber: Hasil 90 kali eksekusi Dijkstra pada graf berarah OpenStreetMap Yogyakarta (LSCC)",
        7, total_slides,
    )

    add_picture_fit(s, os.path.join(OUTPUT_DIR, "fig2_matriks_jarak_dijkstra.png"),
                    Inches(0.55), Inches(1.36), Inches(7.70), Inches(5.54))

    add_stat_block(s, Inches(8.48), Inches(1.38), Inches(4.30), Inches(1.34),
                   f"{data['asymmetry_count']} / 45 Pasangan", "Asimetris (>50 meter)",
                   "Membuktikan jarak pergi d(i,j) ≠ pulang d(j,i) secara nyata", tint=C_CORAL_TINT, accent=C_CORAL)

    add_box(s, Inches(8.48), Inches(2.90), Inches(4.30), Inches(3.98), C_CARD, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(8.70), Inches(3.04), Inches(3.86), Inches(0.36),
             "3 Pasangan Paling Asimetris", font_size=14, bold=True, color=C_NAVY)
    asym_bullets = [
        (f"{p['from'].split(' ')[0]} ↔ {p['to'].split(' ')[0]}: ",
         f"{p['forward_km']:.2f} km vs {p['reverse_km']:.2f} km (Δ = {p['diff_km']:.2f} km).")
        for p in asym_top[:3]
    ]
    asym_bullets.append((
        "Implikasi Pemodelan: ",
        "Koridor Jl. Malioboro (V7) satu arah ke selatan membuat jalur balik harus memutar lewat Jl. Mataram / Jl. Bhayangkara; graf tak berarah akan bias."
    ))
    add_bullets(s, Inches(8.68), Inches(3.48), Inches(3.92), Inches(3.26), asym_bullets, font_size=12.5, space_after=10)

    add_notes(s, (
        "Sebanyak 35 dari 45 pasangan destinasi asimetris. Selisih terbesar terjadi antara Malioboro dan Taman Sari "
        "(2,48 km vs 4,00 km, beda 1,52 km) akibat sistem satu arah pusat kota."
    ))

    # =========================================================================
    # SLIDE 8: HASIL TAHAP 2 — SIRKUIT HAMILTON OPTIMAL
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "5 · Hasil Tahap 2 — TSP Held-Karp",
        f"Sirkuit Hamilton minimum memotong lintasan menjadi {opt_d['dist_km']:.2f} km dan menghemat {rev['extra_km']:.2f} km dibanding arah balik",
        "Sumber: Hasil TSP Eksak Held-Karp (Skenario A — Bobot Jarak) pada matriks asimetris 10×10",
        8, total_slides,
    )

    add_picture_fit(s, os.path.join(OUTPUT_DIR, "fig3_graf_abstrak_tsp.png"),
                    Inches(0.55), Inches(1.36), Inches(7.15), Inches(5.54))

    short_tbl = {
        "V0": "Tugu", "V1": "Keraton", "V2": "SKE", "V3": "Taman Sari",
        "V4": "Gembira Loka", "V5": "Desa Code", "V6": "Monjali",
        "V7": "Malioboro", "V8": "Tambakboyo", "V9": "Bend. Lepen",
    }
    seg_rows = opt_d["segments"]
    t_seg = s.shapes.add_table(len(seg_rows) + 1, 4, Inches(7.90), Inches(1.38), Inches(4.88), Inches(4.16)).table
    for i, w in enumerate([Inches(0.46), Inches(2.62), Inches(0.90), Inches(0.90)]):
        t_seg.columns[i].width = w
    for j, h in enumerate(["#", "Segmen Rute Optimal", "Jarak", "Waktu"]):
        style_cell(t_seg.cell(0, j), h, font_size=10, bold=True, color=C_WHITE, fill_color=C_NAVY,
                   align=PP_ALIGN.CENTER if j != 1 else PP_ALIGN.LEFT)
    for i, seg in enumerate(seg_rows, 1):
        bg = C_WHITE if i % 2 == 1 else C_CARD
        row_v = [str(seg["step"]), f"{seg['from_code']} {short_tbl[seg['from_code']]} → {seg['to_code']} {short_tbl[seg['to_code']]}",
                 f"{seg['dist_km']:.2f} km", f"{seg['time_min']:.1f} m"]
        for j, v in enumerate(row_v):
            style_cell(t_seg.cell(i, j), v, font_size=9.5, bold=(j == 0), color=C_TEXT, fill_color=bg,
                       align=PP_ALIGN.CENTER if j != 1 else PP_ALIGN.LEFT)

    add_box(s, Inches(7.90), Inches(5.68), Inches(4.88), Inches(1.20), C_AMBER_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(8.10), Inches(5.78), Inches(4.48), Inches(0.30),
             "So What · Dampak Arah Putaran Graf Berarah", font_size=11.5, bold=True, color=C_AMBER)
    add_text(s, Inches(8.10), Inches(6.10), Inches(4.48), Inches(0.72),
             f"Berlawanan jarum jam (V0→V7→V1→…): {opt_d['dist_km']:.2f} km.\nMembalik urutan yang sama menjadi searah jarum jam: {rev['dist_km']:.2f} km (+{rev['extra_km']:.2f} km penalti melawan arus Malioboro).",
             font_size=10.5, color=C_TEXT)

    add_notes(s, (
        "Sirkuit Hamilton optimal berjarak 37,90 km dengan arah berlawanan jarum jam. Jika arahnya dibalik, "
        "jarak bertambah 1,04 km karena melawan arus satu arah di pusat kota."
    ))

    # =========================================================================
    # SLIDE 9: PETA RUTE NYATA (NAIF VS OPTIMAL)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "5 · Visualisasi Rute pada Peta Aktual",
        f"Rute Dijkstra + TSP mengubah lintasan bersilangan {naive['dist_km']:.2f} km menjadi putaran melingkar {opt_d['dist_km']:.2f} km (-{save_dist_pct:.1f}%)",
        "Sumber: Proyeksi lintasan jalan terpendek Dijkstra pada OpenStreetMap Kota Yogyakarta (10 destinasi Kaggle)",
        9, total_slides,
    )

    add_picture_fit(s, os.path.join(OUTPUT_DIR, "fig4_peta_rute_perbandingan.png"),
                    Inches(0.55), Inches(1.36), Inches(12.23), Inches(4.82))

    add_box(s, Inches(0.55), Inches(6.28), Inches(6.00), Inches(0.64), C_CORAL_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(0.75), Inches(6.36), Inches(5.60), Inches(0.48),
             f"Rute Naif (Rating): {naive['dist_km']:.2f} km · {naive['time_min']:.1f} mnt · {naive['fuel_liter']:.2f} L (Rp {naive['fuel_cost_idr']:,})",
             font_size=12, bold=True, color=C_CORAL, anchor=MSO_ANCHOR.MIDDLE)

    add_box(s, Inches(6.78), Inches(6.28), Inches(6.00), Inches(0.64), C_TEAL_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(6.98), Inches(6.36), Inches(5.60), Inches(0.48),
             f"Dijkstra + TSP Optimal: {opt_d['dist_km']:.2f} km · {opt_d['time_min']:.1f} mnt · Hemat {save_dist_km:.2f} km (-{save_dist_pct:.1f}%)",
             font_size=12, bold=True, color=C_TEAL, anchor=MSO_ANCHOR.MIDDLE)

    add_notes(s, (
        "Perbandingan langsung di atas peta jalan Yogyakarta menunjukkan rute naif (kiri) saling bersilangan "
        "sejauh 52,96 km, sementara rute optimal (kanan) membentuk satu putaran bersih 37,90 km."
    ))

    # =========================================================================
    # SLIDE 10: DILEMA BBM VS WAKTU & BENCHMARK
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "5 · Evaluasi Kinerja & Dilema BBM vs Waktu",
        "Pengubahan bobot jarak ke waktu membuktikan dilema BBM vs waktu: +1,91 km menghemat 20,4 menit",
        "Asumsi estimasi BBM: 12 km/liter Pertalite Rp 10.000/L · Waktu tempuh berbasis kecepatan kelas jalan OSM",
        10, total_slides,
    )

    add_picture_fit(s, os.path.join(OUTPUT_DIR, "fig5_perbandingan_skenario.png"),
                    Inches(0.55), Inches(1.36), Inches(12.23), Inches(3.96))

    add_stat_block(s, Inches(0.55), Inches(5.46), Inches(3.92), Inches(1.42),
                   f"-{save_dist_pct:.1f}% Jarak & BBM", "Skenario A · Hemat BBM",
                   f"{opt_d['dist_km']:.2f} km ({opt_d['fuel_liter']:.2f} L · Rp {opt_d['fuel_cost_idr']:,})\nHemat {save_dist_km:.2f} km dibanding rute naif",
                   tint=C_TEAL_TINT, accent=C_TEAL)

    add_stat_block(s, Inches(4.70), Inches(5.46), Inches(3.92), Inches(1.42),
                   f"-{save_time_b_pct:.1f}% Waktu", "Skenario B · Rute Tercepat",
                   f"{opt_t['time_min']:.1f} mnt ({opt_t['dist_km']:.2f} km, hanya +1,91 km)\nLebih cepat 20,4 mnt (-20,6%) vs Skenario A",
                   tint=C_CARD, accent=C_BLUE)

    add_stat_block(s, Inches(8.85), Inches(5.46), Inches(3.93), Inches(1.42),
                   f"{speedup_bf:.0f}× Lebih Cepat", "Keunggulan Held-Karp DP",
                   f"{opt_d['runtime_ms']:.2f} ms vs Brute-Force {opt_d['bruteforce_ms']:.1f} ms\nNearest Neighbor meleset +8,0% ({nn['dist_km']:.2f} km)",
                   tint=C_AMBER_TINT, accent=C_AMBER)

    add_notes(s, (
        "Mengubah bobot Dijkstra dari jarak ke waktu membuktikan dilema BBM vs waktu secara kuantitatif: "
        "jarak naik tipis 1,91 km karena memilih arteri/Ring Road, tetapi waktu berkendara turun 20,4 menit."
    ))

    # =========================================================================
    # SLIDE 11: MAKNA PRAKTIS & REKOMENDASI
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "5 · Makna Hasil & Rekomendasi",
        "Rute searah arus Malioboro memberi penghematan BBM 28,4% dan waktu hingga 36,2% bagi wisatawan dan travel",
        "Sintesis implikasi praktis dari eksperimen graf berarah berbobot Kota Yogyakarta",
        11, total_slides,
    )

    add_box(s, Inches(0.55), Inches(1.42), Inches(5.96), Inches(4.36), C_TEAL_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(0.80), Inches(1.62), Inches(5.46), Inches(0.38),
             "Implikasi bagi Wisatawan One-Day Trip", font_size=16, bold=True, color=C_TEAL)
    add_bullets(s, Inches(0.78), Inches(2.14), Inches(5.50), Inches(3.48), [
        ("Ikuti arus satu arah sejak awal: ", "Mulai V0 Tugu → V7 Malioboro → V1 Keraton → V3 Taman Sari agar tidak terkena penalti +1,04 km."),
        ("Pilih skenario adaptif: ", "Skenario A (37,90 km) untuk wisata hemat biaya; Skenario B (78,6 mnt) saat jadwal padat."),
        ("Hindari urutan berbasis rating: ", "Mengunjungi tempat dari rating tertinggi menambah >15 km dan >44 menit di jalan."),
    ], font_size=14, space_after=14)

    add_box(s, Inches(6.82), Inches(1.42), Inches(5.96), Inches(4.36), C_CARD, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(7.07), Inches(1.62), Inches(5.46), Inches(0.38),
             "Implikasi bagi Agen Travel & Sistem Navigasi", font_size=16, bold=True, color=C_NAVY)
    add_bullets(s, Inches(7.05), Inches(2.14), Inches(5.50), Inches(3.48), [
        ("Efisiensi operasional nyata: ", "Pemangkasan 28,4% jarak tempuh langsung menekan biaya BBM dan keausan armada harian."),
        ("Pemilihan algoritma yang tepat: ", "Untuk ≤15 titik, Held-Karp DP tetap instan (milidetik) dan menghindari error +8% metode greedy."),
        ("Wajib graf berarah: ", "Perencanaan rute kota padat jalan satu arah harus memakai Asymmetric TSP, bukan jarak garis lurus."),
    ], font_size=14, space_after=14)

    add_box(s, Inches(0.55), Inches(5.96), Inches(12.23), Inches(0.88), C_NAVY, rounded=True)
    add_text(s, Inches(0.82), Inches(6.06), Inches(11.70), Inches(0.68),
             f"Temuan Inti: Integrasi Dijkstra + Asymmetric TSP menjawab permasalahan rute harian secara terukur — hemat {save_dist_km:.2f} km BBM (Skenario A) dan hingga {naive['time_min'] - opt_t['time_min']:.1f} menit perjalanan (Skenario B).",
             font_size=14, bold=True, color=C_WHITE, anchor=MSO_ANCHOR.MIDDLE)

    add_notes(s, (
        "Hasil teori graf diterjemahkan langsung ke panduan praktis: arah putaran yang mengikuti arus Malioboro "
        "serta fleksibilitas memilih skenario hemat BBM atau hemat waktu."
    ))

    # =========================================================================
    # SLIDE 12: KETERBATASAN & PENGEMBANGAN LANJUTAN
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "6 · Keterbatasan Data & Model",
        "Model masih menggunakan kecepatan statis tanpa jam buka (time windows), membuka peluang ekstensi TSPTW",
        "Evaluasi keterbatasan data publik dan asumsi pemodelan untuk transparansi ilmiah",
        12, total_slides,
    )

    limits = [
        ("1 · Bobot Waktu Bersifat Statis", C_CORAL,
         "Waktu tempuh memakai kecepatan rata-rata kelas jalan OSM (16–48 km/jam), belum memperhitungkan kemacetan real-time pada jam sibuk atau akhir pekan di Malioboro."),
        ("2 · Belum Memuat Jam Buka (Time Windows)", C_AMBER,
         "TSP klasik belum membatasi jam operasional objek wisata (mis. Keraton tutup pukul 14.00 WIB) maupun lama waktu kunjungan di setiap destinasi."),
        ("3 · Snapshot Dataset & Jarak Snapping", C_BLUE,
         "Data destinasi Kaggle merupakan snapshot statis; koordinat POI dipetakan ke simpul jalan OSM terdekat berjarak 9,5–152,4 m (area parkir/gerbang)."),
        ("4 · Estimasi Konsumsi BBM Linear", C_NAVY,
         "Perhitungan BBM mengasumsikan efisiensi konstan 12 km/L tanpa faktor stop-and-go di persimpangan lampu lalu lintas."),
    ]
    for idx, (head, col, desc) in enumerate(limits):
        lx = Inches(0.55 + (idx % 2) * 6.26)
        ty = Inches(1.42 + (idx // 2) * 2.10)
        add_box(s, lx, ty, Inches(5.97), Inches(1.88), C_CARD, border_color=C_BORDER, rounded=True)
        add_text(s, lx + Inches(0.24), ty + Inches(0.18), Inches(5.50), Inches(0.36), head, font_size=14.5, bold=True, color=col)
        add_text(s, lx + Inches(0.24), ty + Inches(0.60), Inches(5.50), Inches(1.16), desc, font_size=13, color=C_TEXT)

    add_box(s, Inches(0.55), Inches(5.68), Inches(12.23), Inches(1.18), C_TEAL_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(0.80), Inches(5.78), Inches(11.73), Inches(0.32),
             "Arah Pengembangan Lanjutan (Future Work)", font_size=13.5, bold=True, color=C_TEAL)
    add_text(s, Inches(0.80), Inches(6.12), Inches(11.73), Inches(0.64),
             "• Integrasi API lalu lintas real-time (Time-Dependent Dijkstra) untuk bobot graf dinamis sesuai jam keberangkatan.\n"
             "• Ekstensi ke TSP with Time Windows (TSPTW) & Vehicle Routing Problem (VRP) untuk penjadwalan multi-armada wisata.",
             font_size=12.5, color=C_TEXT)

    add_notes(s, (
        "Kami menyampaikan 4 keterbatasan model secara jujur: bobot waktu statis, belum adanya time windows, "
        "jarak snapping POI hingga 152 m, dan konsumsi BBM konstan."
    ))

    # =========================================================================
    # SLIDE 13: KESIMPULAN UTAMA, LINK DATABASE & DAFTAR PUSTAKA (Q&A SLIDE)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_academic_frame(
        s, "7 · Kesimpulan & Referensi (Tampil Selama Sesi Tanya Jawab)",
        f"Integrasi Dijkstra + Held-Karp TSP memangkas jarak {save_dist_pct:.1f}% dan waktu hingga {save_time_b_pct:.1f}% pada jaringan jalan nyata Yogyakarta",
        "Lampiran Classroom: Presentasi (.pptx & .pdf) · Syntax Python (analisis_rute_wisata_jogja.py) · Link Database Publik · Versi HTML Interaktif",
        13, total_slides,
    )

    add_box(s, Inches(0.55), Inches(1.42), Inches(6.12), Inches(5.40), C_TEAL_TINT, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(0.80), Inches(1.62), Inches(5.62), Inches(0.40),
             "Kesimpulan Utama", font_size=17, bold=True, color=C_TEAL)
    add_bullets(s, Inches(0.78), Inches(2.14), Inches(5.66), Inches(4.46), [
        ("Asimetri Jalan Nyata: ", f"Graf OSM Yogyakarta ({osm['lscc_nodes']:,} simpul, {osm['lscc_edges']:,} sisi) menunjukkan 35/45 pasang destinasi asimetris hingga 1,52 km; arah balik menambah +1,04 km."),
        ("Efisiensi Jarak & BBM: ", f"Skenario A memangkas jarak dari {naive['dist_km']:.2f} km menjadi {opt_d['dist_km']:.2f} km (hemat {save_dist_km:.2f} km atau {save_dist_pct:.1f}%)."),
        ("Trade-Off Waktu Tempuh: ", f"Skenario B memangkas waktu menjadi {opt_t['time_min']:.1f} menit (-{save_time_b_pct:.1f}% vs Naif; 20,4 menit lebih cepat dari Skenario A) dengan tambahan jarak hanya 1,91 km."),
        ("Keunggulan Held-Karp DP: ", f"Menjamin solusi optimal global dalam {opt_d['runtime_ms']:.2f} ms ({speedup_bf:.0f}× lebih cepat dari Brute-Force & 8,0% lebih hemat dari Nearest Neighbor)."),
    ], font_size=13.5, space_after=14)

    add_box(s, Inches(6.92), Inches(1.42), Inches(5.86), Inches(2.42), C_CARD, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(7.16), Inches(1.58), Inches(5.38), Inches(0.36),
             "Link Database Publik yang Digunakan", font_size=15, bold=True, color=C_NAVY)
    add_bullets(s, Inches(7.14), Inches(2.00), Inches(5.42), Inches(1.74), [
        ("Repositori GitHub (Data & Kode): ", "https://github.com/Rafif-keren/uas-teori-graf-wisata-jogja"),
        ("Kaggle Destinasi Wisata: ", "https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination"),
        ("OpenStreetMap (Jaringan Jalan): ", "https://www.openstreetmap.org/ · https://download.geofabrik.de/asia/indonesia.html"),
    ], font_size=11.0, space_after=6)

    add_box(s, Inches(6.92), Inches(4.04), Inches(5.86), Inches(2.78), C_CARD, border_color=C_BORDER, rounded=True)
    add_text(s, Inches(7.16), Inches(4.20), Inches(5.38), Inches(0.36),
             "Daftar Pustaka", font_size=15, bold=True, color=C_NAVY)
    add_bullets(s, Inches(7.14), Inches(4.62), Inches(5.42), Inches(2.08), [
        ("Bondy, J. A., & Murty, U. S. R. (1977). ", "Graph Theory with Applications. London: Macmillan Press."),
        ("Held, M., & Karp, R. M. (1962). ", "A dynamic programming approach to sequencing problems. J. SIAM, 10(1), 196–210."),
        ("Munir, R. (2005). ", "Matematika Diskrit. Bandung: Informatika Bandung."),
        ("Rosen, K. H. (2003). ", "Discrete Mathematics and Its Applications. New York: McGraw-Hill."),
    ], font_size=11.5, space_after=7)

    add_notes(s, (
        "Demikian presentasi kami. Slide kesimpulan dan sumber dataset ini tetap kami tampilkan sebagai "
        "acuan selama sesi tanya jawab. Terima kasih."
    ))

    pptx_path = os.path.join(OUTPUT_DIR, "Presentasi_UAS_Teori_Graf_Wisata_Jogja.pptx")
    prs.save(pptx_path)
    print(f"SAVED ACADEMIC PPTX -> {pptx_path}")


if __name__ == "__main__":
    build_presentation()
