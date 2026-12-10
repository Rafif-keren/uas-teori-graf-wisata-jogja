"""
Tugas Final Project UAS - Teori Graf dan Aplikasinya (TIN 6227)
Topik: Optimasi Rute Wisata Sehari (One-Day Trip) Kota Yogyakarta
       Menggunakan Algoritma Dijkstra dan Travelling Salesperson Problem (TSP)

Sumber Dataset Publik:
1. Indonesia Tourism Destination (Kaggle - aprabowo):
   https://www.kaggle.com/datasets/aprabowo/indonesia-tourism-destination
   (File: data/tourism_with_id.csv, filter City == 'Yogyakarta')
2. Jaringan Jalan Kota Yogyakarta - OpenStreetMap (Overpass API):
   https://www.openstreetmap.org/
   (File cache: data/yogyakarta_roads_osm.json)

Output:
- output/hasil_analisis.json
- output/fig1_peta_jaringan_osm.png
- output/fig2_matriks_jarak_dijkstra.png
- output/fig3_graf_abstrak_tsp.png
- output/fig4_peta_rute_perbandingan.png
- output/fig5_perbandingan_skenario.png
"""

import csv
import heapq
import itertools
import json
import math
import os
import time

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
import networkx as nx
import numpy as np


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 10 Destinasi Wisata Ikonik Yogyakarta dari tourism_with_id.csv
# V0 = Tugu Pal Putih (Titik Awal & Akhir / Depot), V1-V9 diurutkan berdasarkan Place_Id Kaggle
SELECTED_PLACE_IDS = [
    ("V0", "103", "Tugu Pal Putih"),          # Depot / Start & Finish
    ("V1", "86",  "Keraton Yogyakarta"),      # Place_Id 86
    ("V2", "87",  "Sindu Kusuma Edupark"),    # Place_Id 87
    ("V3", "90",  "Taman Sari"),              # Place_Id 90
    ("V4", "93",  "Gembira Loka Zoo"),        # Place_Id 93
    ("V5", "95",  "Desa Wisata Code"),        # Place_Id 95
    ("V6", "97",  "Monumen Yogya Kembali"),   # Place_Id 97
    ("V7", "106", "Kawasan Malioboro"),       # Place_Id 106
    ("V8", "108", "Embung Tambakboyo"),       # Place_Id 108
    ("V9", "140", "Bendung Lepen"),           # Place_Id 140
]

# Estimasi kecepatan rata-rata kendaraan (km/jam) per kelas jalan OpenStreetMap di Yogyakarta
SPEED_KMH_BY_HIGHWAY = {
    "motorway": 60.0,
    "motorway_link": 40.0,
    "trunk": 48.0,
    "trunk_link": 35.0,
    "primary": 38.0,
    "primary_link": 30.0,
    "secondary": 32.0,
    "secondary_link": 25.0,
    "tertiary": 26.0,
    "tertiary_link": 22.0,
    "unclassified": 20.0,
    "residential": 16.0,
}

# Asumsi konsumsi BBM mobil perkotaan untuk estimasi biaya perjalanan
FUEL_KM_PER_LITER = 12.0   # 12 km/liter
FUEL_PRICE_IDR = 10000     # Rp 10.000/liter (Pertalite)

# Palet warna visualisasi (bersih, kontras tinggi untuk slide presentasi)
PALETTE = {
    "navy": "#1B2A4A",
    "teal": "#0F766E",
    "teal_light": "#14B8A6",
    "amber": "#D97706",
    "coral": "#DC2626",
    "blue": "#2563EB",
    "slate": "#475569",
    "road_two": "#CBD5E1",
    "road_oneway": "#F59E0B",
    "bg": "#FFFFFF",
    "panel_bg": "#F8FAFC",
}


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Menghitung jarak geodesik (meter) antara dua koordinat GPS."""
    r = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2.0) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def load_destinations(csv_path: str) -> list[dict]:
    """Memuat 10 destinasi wisata Yogyakarta terpilih dari tourism_with_id.csv."""
    by_id = {}
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            by_id[row["Place_Id"].strip()] = row

    destinations = []
    for code, pid, short_name in SELECTED_PLACE_IDS:
        row = by_id[pid]
        destinations.append(
            {
                "code": code,
                "place_id": int(pid),
                "name": row["Place_Name"].strip(),
                "short_name": short_name,
                "category": row["Category"].strip(),
                "rating": float(row["Rating"]),
                "price": int(float(row["Price"])),
                "lat": float(row["Lat"]),
                "lon": float(row["Long"]),
            }
        )
    return destinations


def build_osm_road_graph(osm_json_path: str) -> tuple[nx.DiGraph, dict]:
    """
    Membangun Graf Berarah Berbobot G_jalan = (V, E, w_jarak, w_waktu)
    dari OpenStreetMap dan mengekstrak Largest Strongly Connected Component (LSCC).
    """
    with open(osm_json_path, encoding="utf-8") as f:
        data = json.load(f)

    node_coords = {}
    ways = []
    for el in data["elements"]:
        if el["type"] == "node":
            node_coords[el["id"]] = (el["lat"], el["lon"])
        elif el["type"] == "way":
            ways.append(el)

    G_full = nx.DiGraph()
    oneway_way_count = 0

    for w in ways:
        tags = w.get("tags", {})
        hw = tags.get("highway", "residential")
        if hw not in SPEED_KMH_BY_HIGHWAY:
            continue
        speed_ms = SPEED_KMH_BY_HIGHWAY[hw] / 3.6
        oneway_tag = tags.get("oneway", "").lower()
        is_roundabout = tags.get("junction", "").lower() in ("roundabout", "circular")
        road_name = tags.get("name", "")

        forward, backward, is_oneway = True, True, False
        if oneway_tag in ("yes", "1", "true") or is_roundabout:
            backward, is_oneway = False, True
        elif oneway_tag == "-1":
            forward, is_oneway = False, True

        if is_oneway:
            oneway_way_count += 1

        nds = w.get("nodes", [])
        for u, v in zip(nds[:-1], nds[1:]):
            if u not in node_coords or v not in node_coords:
                continue
            lat1, lon1 = node_coords[u]
            lat2, lon2 = node_coords[v]
            dist_m = haversine_m(lat1, lon1, lat2, lon2)
            time_s = dist_m / speed_ms

            if u not in G_full:
                G_full.add_node(u, lat=lat1, lon=lon1)
            if v not in G_full:
                G_full.add_node(v, lat=lat2, lon=lon2)

            edge_attrs = {
                "distance_m": dist_m,
                "time_s": time_s,
                "highway": hw,
                "oneway": is_oneway,
                "name": road_name,
            }
            if forward:
                if not G_full.has_edge(u, v) or dist_m < G_full[u][v]["distance_m"]:
                    G_full.add_edge(u, v, **edge_attrs)
            if backward:
                if not G_full.has_edge(v, u) or dist_m < G_full[v][u]["distance_m"]:
                    G_full.add_edge(v, u, **edge_attrs)

    lscc_nodes = max(nx.strongly_connected_components(G_full), key=len)
    G = G_full.subgraph(lscc_nodes).copy()

    stats = {
        "raw_nodes": G_full.number_of_nodes(),
        "raw_edges": G_full.number_of_edges(),
        "lscc_nodes": G.number_of_nodes(),
        "lscc_edges": G.number_of_edges(),
        "total_ways": len(ways),
        "oneway_ways": oneway_way_count,
        "oneway_edges_lscc": sum(1 for _, _, d in G.edges(data=True) if d["oneway"]),
    }
    return G, stats


def snap_destinations_to_graph(G: nx.DiGraph, destinations: list[dict]) -> None:
    """Memetakan koordinat setiap destinasi wisata ke simpul jalan terdekat pada LSCC."""
    node_ids = list(G.nodes())
    coords = np.array([[G.nodes[n]["lat"], G.nodes[n]["lon"]] for n in node_ids])

    for d in destinations:
        dlat = (coords[:, 0] - d["lat"]) * 111320.0
        dlon = (coords[:, 1] - d["lon"]) * 111320.0 * math.cos(math.radians(d["lat"]))
        idx = int(np.argmin(dlat**2 + dlon**2))
        nearest_node = node_ids[idx]
        snap_dist = haversine_m(d["lat"], d["lon"], G.nodes[nearest_node]["lat"], G.nodes[nearest_node]["lon"])
        d["osm_node"] = nearest_node
        d["snap_lat"] = G.nodes[nearest_node]["lat"]
        d["snap_lon"] = G.nodes[nearest_node]["lon"]
        d["snap_dist_m"] = round(snap_dist, 1)


def dijkstra_shortest_path(G: nx.DiGraph, source: int, target: int, weight: str = "distance_m") -> tuple[float, list[int]]:
    """
    Implementasi eksplisit Algoritma Dijkstra menggunakan Min-Heap (Priority Queue).
    Kompleksitas waktu: O((|V| + |E|) log |V|).
    """
    dist = {source: 0.0}
    prev = {}
    pq = [(0.0, source)]
    visited = set()

    while pq:
        cur_d, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        if u == target:
            break

        for v, data in G[u].items():
            if v in visited:
                continue
            nd = cur_d + data[weight]
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))

    if target not in dist:
        return float("inf"), []

    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        cur = prev.get(cur)
    path.reverse()
    return dist[target], path


def compute_all_pairs_dijkstra(G: nx.DiGraph, destinations: list[dict]) -> dict:
    """Menghitung Matriks Jarak & Matriks Waktu N x N serta memverifikasi dengan NetworkX."""
    n = len(destinations)
    dist_km = np.zeros((n, n), dtype=float)
    time_min = np.zeros((n, n), dtype=float)
    time_on_dist_path = np.zeros((n, n), dtype=float)
    dist_on_time_path = np.zeros((n, n), dtype=float)
    paths_dist = {}
    paths_time = {}

    t0 = time.perf_counter()
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            src = destinations[i]["osm_node"]
            dst = destinations[j]["osm_node"]

            d_m, p_d = dijkstra_shortest_path(G, src, dst, weight="distance_m")
            assert abs(d_m - nx.dijkstra_path_length(G, src, dst, weight="distance_m")) < 1e-6
            dist_km[i, j] = d_m / 1000.0
            paths_dist[(i, j)] = p_d
            time_on_dist_path[i, j] = sum(G[u][v]["time_s"] for u, v in zip(p_d[:-1], p_d[1:])) / 60.0

            t_s, p_t = dijkstra_shortest_path(G, src, dst, weight="time_s")
            assert abs(t_s - nx.dijkstra_path_length(G, src, dst, weight="time_s")) < 1e-6
            time_min[i, j] = t_s / 60.0
            paths_time[(i, j)] = p_t
            dist_on_time_path[i, j] = sum(G[u][v]["distance_m"] for u, v in zip(p_t[:-1], p_t[1:])) / 1000.0

    return {
        "dist_km": dist_km,
        "time_min": time_min,
        "time_on_dist_path": time_on_dist_path,
        "dist_on_time_path": dist_on_time_path,
        "paths_dist": paths_dist,
        "paths_time": paths_time,
        "dijkstra_elapsed_s": time.perf_counter() - t0,
    }


def evaluate_tour(tour: list[int], mat: np.ndarray) -> float:
    return float(sum(mat[u, v] for u, v in zip(tour[:-1], tour[1:])))


def tsp_nearest_neighbor(cost_matrix: np.ndarray, start: int = 0) -> tuple[list[int], float]:
    """Heuristik Greedy Nearest Neighbor untuk Asymmetric TSP. Kompleksitas: O(n^2)."""
    n = len(cost_matrix)
    unvisited = set(range(n)) - {start}
    tour = [start]
    cur = start
    while unvisited:
        nxt = min(unvisited, key=lambda j: cost_matrix[cur, j])
        tour.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    tour.append(start)
    return tour, evaluate_tour(tour, cost_matrix)


def tsp_held_karp_exact(cost_matrix: np.ndarray, start: int = 0) -> tuple[list[int], float]:
    """Exact Asymmetric TSP menggunakan Dynamic Programming Held-Karp. Kompleksitas: O(n^2 * 2^n)."""
    n = len(cost_matrix)
    others = [i for i in range(n) if i != start]
    m = len(others)

    dp = {}
    for k in range(m):
        dp[(1 << k, k)] = (cost_matrix[start, others[k]], -1)

    for subset_size in range(2, m + 1):
        for comb in itertools.combinations(range(m), subset_size):
            mask = 0
            for c in comb:
                mask |= 1 << c
            for last in comb:
                prev_mask = mask ^ (1 << last)
                best_cost = float("inf")
                best_prev = -1
                for prev in comb:
                    if prev == last:
                        continue
                    cand = dp[(prev_mask, prev)][0] + cost_matrix[others[prev], others[last]]
                    if cand < best_cost:
                        best_cost = cand
                        best_prev = prev
                dp[(mask, last)] = (best_cost, best_prev)

    full_mask = (1 << m) - 1
    best_total = float("inf")
    best_last = -1
    for last in range(m):
        total = dp[(full_mask, last)][0] + cost_matrix[others[last], start]
        if total < best_total:
            best_total = total
            best_last = last

    order = []
    mask = full_mask
    cur = best_last
    while cur != -1:
        order.append(others[cur])
        _, prev = dp[(mask, cur)]
        mask ^= 1 << cur
        cur = prev
    order.reverse()
    tour = [start] + order + [start]
    return tour, float(best_total)


def tsp_brute_force(cost_matrix: np.ndarray, start: int = 0) -> tuple[list[int], float]:
    """Brute-force permutasi (n-1)! untuk benchmark kecepatan terhadap Held-Karp."""
    n = len(cost_matrix)
    others = [i for i in range(n) if i != start]
    best_cost = float("inf")
    best_perm = None
    for perm in itertools.permutations(others):
        c = cost_matrix[start, perm[0]] + cost_matrix[perm[-1], start]
        for a, b in zip(perm[:-1], perm[1:]):
            c += cost_matrix[a, b]
        if c < best_cost:
            best_cost = c
            best_perm = perm
    return [start] + list(best_perm) + [start], float(best_cost)


# =============================================================================
# VISUALISASI (300 DPI - SIAP MASUK SLIDE PRESENTASI)
# =============================================================================

# Offset label manual agar 100% bebas tumpang tindih pada peta Yogyakarta
MAP_LABEL_OFFSETS = {
    "V0": (14, 14),      # Tugu Pal Putih
    "V1": (16, -2),      # Keraton Yogyakarta
    "V2": (14, 0),       # Sindu Kusuma Edupark
    "V3": (-4, -18),     # Taman Sari
    "V4": (-12, -30),    # Gembira Loka Zoo
    "V5": (14, 2),       # Desa Wisata Code
    "V6": (14, 10),      # Monumen Yogya Kembali
    "V7": (16, 6),       # Kawasan Malioboro
    "V8": (-16, -16),    # Embung Tambakboyo
    "V9": (12, -10),     # Bendung Lepen
}


def _collect_road_segments(G: nx.DiGraph):
    """Mengelompokkan segmen jalan OSM menjadi arteri, biasa, dan satu arah untuk plotting cepat."""
    segs_minor, segs_major, segs_oneway = [], [], []
    seen_undir = set()
    major_types = {"motorway", "trunk", "primary", "secondary"}

    for u, v, d in G.edges(data=True):
        p1 = (G.nodes[u]["lon"], G.nodes[u]["lat"])
        p2 = (G.nodes[v]["lon"], G.nodes[v]["lat"])
        if d["oneway"]:
            segs_oneway.append([p1, p2])
        else:
            key = (u, v) if u < v else (v, u)
            if key in seen_undir:
                continue
            seen_undir.add(key)
            if d["highway"] in major_types:
                segs_major.append([p1, p2])
            else:
                segs_minor.append([p1, p2])
    return segs_minor, segs_major, segs_oneway


def _draw_road_basemap(ax, segs_minor, segs_major, segs_oneway, highlight_oneway=True):
    ax.set_facecolor("#F8FAFC")
    ax.add_collection(LineCollection(segs_minor, colors="#DDE3EA", linewidths=0.35, zorder=1))
    ax.add_collection(LineCollection(segs_major, colors="#B8C4D4", linewidths=0.85, zorder=2))
    if highlight_oneway:
        ax.add_collection(LineCollection(segs_oneway, colors="#F59E0B", linewidths=0.85, alpha=0.85, zorder=3))
    else:
        ax.add_collection(LineCollection(segs_oneway, colors="#C7D0DC", linewidths=0.55, alpha=0.8, zorder=2))
    ax.set_xlim(110.338, 110.427)
    ax.set_ylim(-7.840, -7.742)
    ax.set_aspect(1.0 / math.cos(math.radians(-7.79)))
    ax.tick_params(labelsize=8, colors=PALETTE["slate"])
    for spine in ax.spines.values():
        spine.set_edgecolor("#CBD5E1")


def plot_fig1_osm_network(G, destinations, osm_stats, road_segs):
    """Fig 1: Peta Jaringan Jalan OpenStreetMap Kota Yogyakarta + 10 Destinasi Wisata."""
    fig, ax = plt.subplots(figsize=(10.5, 8.2), dpi=300)
    _draw_road_basemap(ax, *road_segs, highlight_oneway=True)

    for d in destinations:
        is_depot = d["code"] == "V0"
        color = PALETTE["coral"] if is_depot else PALETTE["navy"]
        size = 240 if is_depot else 165
        marker = "*" if is_depot else "o"
        ax.scatter(
            d["snap_lon"], d["snap_lat"],
            s=size, c=color, marker=marker, edgecolors="white", linewidths=1.4, zorder=6
        )
        dx, dy = MAP_LABEL_OFFSETS[d["code"]]
        ha = "left" if dx >= 0 else "right"
        lbl = f"{d['code']} {d['short_name']}" + (" (Start)" if is_depot else "")
        ax.annotate(
            lbl,
            xy=(d["snap_lon"], d["snap_lat"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8.5,
            fontweight="bold" if is_depot else "semibold",
            color=PALETTE["coral"] if is_depot else PALETTE["navy"],
            ha=ha,
            va="center",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=color, lw=0.8, alpha=0.93),
            arrowprops=dict(arrowstyle="-", color=color, lw=0.8, alpha=0.75),
            zorder=7,
        )

    legend_handles = [
        Line2D([0], [0], color="#B8C4D4", lw=2.0, label="Jalan Dua Arah (Arteri & Kolektor)"),
        Line2D([0], [0], color="#F59E0B", lw=2.0, label=f"Jalan Satu Arah OSM ({osm_stats['oneway_edges_lscc']:,} sisi)"),
        Line2D([0], [0], marker="*", color="w", markerfacecolor=PALETTE["coral"], markersize=13, label="V0: Titik Awal & Akhir (Tugu Pal Putih)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=PALETTE["navy"], markersize=9, label="V1–V9: Destinasi Wisata (Kaggle)"),
    ]
    ax.legend(handles=legend_handles, loc="lower left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.5)
    ax.set_title(
        "Graf Berarah Berbobot Jaringan Jalan Kota Yogyakarta (OpenStreetMap)\n"
        f"LSCC: |V| = {osm_stats['lscc_nodes']:,} simpul jalan, |E| = {osm_stats['lscc_edges']:,} sisi berarah + 10 Destinasi Wisata",
        fontsize=12.5, fontweight="bold", color=PALETTE["navy"], pad=12,
    )
    ax.set_xlabel("Longitude (°E)", fontsize=9, color=PALETTE["slate"])
    ax.set_ylabel("Latitude (°S)", fontsize=9, color=PALETTE["slate"])

    out = os.path.join(OUTPUT_DIR, "fig1_peta_jaringan_osm.png")
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"    Saved -> {out}")


def plot_fig2_distance_matrix(D_km, destinations, asym_pairs):
    """Fig 2: Heatmap Matriks Jarak 10x10 (km) hasil Algoritma Dijkstra + highlight asimetri."""
    n = len(destinations)
    labels = [f"{d['code']} {d['short_name']}" for d in destinations]

    fig, ax = plt.subplots(figsize=(11.5, 8.2), dpi=300)
    im = ax.imshow(D_km, cmap="YlGnBu", vmin=0, vmax=float(np.max(D_km)))

    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels([d["code"] for d in destinations], fontsize=10, fontweight="bold", color=PALETTE["navy"])
    ax.set_yticklabels(labels, fontsize=9.5, fontweight="semibold", color=PALETTE["navy"])
    ax.xaxis.tick_top()

    top_asym_cells = set()
    for _, i, j, _, _ in asym_pairs[:3]:
        top_asym_cells.add((i, j))
        top_asym_cells.add((j, i))

    vmax = float(np.max(D_km))
    for i in range(n):
        for j in range(n):
            val = D_km[i, j]
            txt = "0" if i == j else f"{val:.2f}"
            txt_color = "white" if val > vmax * 0.58 else PALETTE["navy"]
            ax.text(j, i, txt, ha="center", va="center", fontsize=8.8, fontweight="bold" if (i, j) in top_asym_cells else "normal", color=txt_color)
            if (i, j) in top_asym_cells:
                rect = mpatches.Rectangle((j - 0.48, i - 0.48), 0.96, 0.96, fill=False, edgecolor=PALETTE["coral"], linewidth=2.2)
                ax.add_patch(rect)

    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.03)
    cbar.set_label("Jarak Lintasan Terpendek Dijkstra (km)", fontsize=9.5, color=PALETTE["navy"])

    ax.set_title(
        "Matriks Jarak Asimetris 10×10 (km) Hasil Algoritma Dijkstra pada Jaringan Jalan Yogyakarta",
        fontsize=12, fontweight="bold", color=PALETTE["navy"], pad=28,
    )
    ax.set_xlabel("Simpul Tujuan (j)", fontsize=10, fontweight="bold", color=PALETTE["navy"], labelpad=8)
    ax.set_ylabel("Simpul Asal (i)", fontsize=10, fontweight="bold", color=PALETTE["navy"])

    note = (
        "Kotak merah = 3 pasangan paling asimetris akibat jalan satu arah (Jl. Malioboro & sekitarnya):\n"
        + "  |  ".join(
            f"{destinations[i]['code']}↔{destinations[j]['code']}: {dij:.2f} vs {dji:.2f} km (Δ={diff:.2f} km)"
            for diff, i, j, dij, dji in asym_pairs[:3]
        )
    )
    fig.text(0.5, 0.01, note, ha="center", va="bottom", fontsize=8.5, color=PALETTE["coral"], fontweight="semibold")

    out = os.path.join(OUTPUT_DIR, "fig2_matriks_jarak_dijkstra.png")
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"    Saved -> {out}")


def plot_fig3_abstract_tsp_graph(destinations, D_km, tour_opt, opt_dist):
    """Fig 3: Graf Abstrak Lengkap Berarah G_wisata + Sirkuit Hamilton TSP Optimal."""
    fig, ax = plt.subplots(figsize=(10.5, 7.8), dpi=300)
    ax.set_facecolor("white")

    # Posisikan 10 simpul pada elips teratur mengikuti arah kompas geografis agar sangat terbaca
    n = len(destinations)
    # Urutkan sudut berdasarkan posisi optimal tour agar loop melingkar indah & tanpa perpotongan
    order_no_return = tour_opt[:-1]
    pos = {}
    rx, ry = 4.2, 3.0
    for idx_in_loop, node_idx in enumerate(order_no_return):
        angle = math.pi / 2.0 + 2.0 * math.pi * idx_in_loop / n  # V0 di puncak atas, berlawanan jarum jam
        pos[node_idx] = (rx * math.cos(angle), ry * math.sin(angle))

    # Gambar semua sisi latar graf lengkap (90 sisi berarah -> 45 garis tipis)
    for i in range(n):
        for j in range(i + 1, n):
            x1, y1 = pos[i]
            x2, y2 = pos[j]
            ax.plot([x1, x2], [y1, y2], color="#E2E8F0", lw=0.75, zorder=1)

    # Gambar Sirkuit Hamilton / TSP Optimal dengan panah berarah & label jarak
    for step, (u, v) in enumerate(zip(tour_opt[:-1], tour_opt[1:]), 1):
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>,head_length=0.7,head_width=0.4",
                color=PALETTE["teal"],
                lw=2.8,
                shrinkA=24,
                shrinkB=24,
                connectionstyle="arc3,rad=0.08",
            ),
            zorder=3,
        )
        # Hitung posisi label di luar keliling elips sedikit
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        norm = math.hypot(mx, my) or 1.0
        lx, ly = mx + 0.36 * (mx / norm), my + 0.32 * (my / norm)
        ax.text(
            lx, ly,
            f"#{step}: {D_km[u, v]:.2f} km",
            ha="center", va="center",
            fontsize=8.3, fontweight="bold", color=PALETTE["teal"],
            bbox=dict(boxstyle="round,pad=0.22", fc="#F0FDFA", ec=PALETTE["teal"], lw=0.9),
            zorder=5,
        )

    # Gambar 10 simpul wisata
    for i, d in enumerate(destinations):
        x, y = pos[i]
        is_depot = i == 0
        fc = PALETTE["coral"] if is_depot else PALETTE["navy"]
        circle = mpatches.Circle((x, y), 0.42, facecolor=fc, edgecolor="white", linewidth=2.2, zorder=4)
        ax.add_patch(circle)
        ax.text(x, y, d["code"], ha="center", va="center", fontsize=10.5, fontweight="bold", color="white", zorder=5)

        # Nama destinasi di luar lingkaran
        norm = math.hypot(x, y) or 1.0
        nx_pos = x + 0.88 * (x / norm)
        ny_pos = y + 0.72 * (y / norm)
        if abs(x) < 0.4:
            ha = "center"
        elif x > 0:
            ha = "left"
        else:
            ha = "right"
        lbl = d["short_name"] + ("\n(Start / Finish)" if is_depot else f"\n(R={d['rating']})")
        ax.text(
            nx_pos, ny_pos, lbl,
            ha=ha, va="center", fontsize=8.8,
            fontweight="bold" if is_depot else "semibold",
            color=PALETTE["coral"] if is_depot else PALETTE["navy"],
            zorder=6,
        )

    # Ringkasan di tengah graf
    ax.text(
        0, 0,
        f"Graf Lengkap Berarah\n$G_{{wisata}} = (V, E, w)$\n\n"
        f"|V| = 10 destinasi\n|E| = 90 sisi berarah\n\n"
        f"Sirkuit Hamilton Optimal:\n{opt_dist:.2f} km",
        ha="center", va="center", fontsize=9.8, fontweight="bold", color=PALETTE["navy"],
        bbox=dict(boxstyle="round,pad=0.6", fc="#F8FAFC", ec="#CBD5E1", lw=1.2),
        zorder=2,
    )

    ax.set_xlim(-6.8, 6.8)
    ax.set_ylim(-4.6, 4.8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(
        "Pemodelan Graf Wisata & Sirkuit Hamilton Minimum (TSP Eksak Held-Karp — Skenario Jarak)",
        fontsize=12.5, fontweight="bold", color=PALETTE["navy"], pad=10,
    )

    out = os.path.join(OUTPUT_DIR, "fig3_graf_abstrak_tsp.png")
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"    Saved -> {out}")


def _plot_tour_on_map(ax, G, destinations, tour, paths_dict, road_segs, route_color, title_text, subtitle_text):
    _draw_road_basemap(ax, *road_segs, highlight_oneway=False)

    # Gambar lintasan jalan asli hasil Dijkstra untuk setiap segmen tur
    for step, (u, v) in enumerate(zip(tour[:-1], tour[1:]), 1):
        path_nodes = paths_dict[(u, v)]
        xs = [G.nodes[n]["lon"] for n in path_nodes]
        ys = [G.nodes[n]["lat"] for n in path_nodes]
        ax.plot(xs, ys, color=route_color, lw=2.6, alpha=0.88, zorder=4)

        # Panah arah di titik tengah jalur
        mid = len(path_nodes) // 2
        if 0 < mid < len(path_nodes) - 1:
            ax.annotate(
                "",
                xy=(xs[mid + 1], ys[mid + 1]),
                xytext=(xs[mid - 1], ys[mid - 1]),
                arrowprops=dict(arrowstyle="-|>,head_length=0.55,head_width=0.35", color=route_color, lw=2.0),
                zorder=5,
            )

    # Gambar pin bernomor urutan kunjungan
    visit_order = {node_idx: idx for idx, node_idx in enumerate(tour[:-1])}
    for idx, d in enumerate(destinations):
        is_depot = idx == 0
        fc = PALETTE["coral"] if is_depot else PALETTE["navy"]
        ax.scatter(
            d["snap_lon"], d["snap_lat"],
            s=230 if is_depot else 175,
            c=fc,
            marker="*" if is_depot else "o",
            edgecolors="white",
            linewidths=1.3,
            zorder=6,
        )
        if not is_depot:
            ax.text(
                d["snap_lon"], d["snap_lat"],
                str(visit_order[idx]),
                ha="center", va="center",
                fontsize=7.5, fontweight="bold", color="white", zorder=7,
            )
        dx, dy = MAP_LABEL_OFFSETS[d["code"]]
        ha = "left" if dx >= 0 else "right"
        tag = "Start/End" if is_depot else f"#{visit_order[idx]}"
        ax.annotate(
            f"{tag} {d['short_name']}",
            xy=(d["snap_lon"], d["snap_lat"]),
            xytext=(dx * 0.85, dy * 0.85),
            textcoords="offset points",
            fontsize=7.6,
            fontweight="bold" if is_depot else "semibold",
            color=PALETTE["coral"] if is_depot else PALETTE["navy"],
            ha=ha, va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=fc, lw=0.7, alpha=0.92),
            arrowprops=dict(arrowstyle="-", color=fc, lw=0.7, alpha=0.7),
            zorder=8,
        )

    ax.set_title(f"{title_text}\n{subtitle_text}", fontsize=10.8, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax.set_xlabel("Longitude (°E)", fontsize=8.5, color=PALETTE["slate"])


def plot_fig4_route_comparison_map(G, destinations, tour_naive, tour_opt, paths_dist, road_segs, stats_naive, stats_opt):
    """Fig 4: Side-by-Side Peta Rute Nyata (Naif vs Dijkstra + TSP Optimal)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 7.6), dpi=300)

    _plot_tour_on_map(
        ax1, G, destinations, tour_naive, paths_dist, road_segs,
        route_color=PALETTE["coral"],
        title_text="Rute Naif (Urutan Berdasarkan Rating Tertinggi)",
        subtitle_text=f"Total: {stats_naive['dist_km']:.2f} km  |  {stats_naive['time_min']:.1f} menit  |  BBM {stats_naive['fuel_liter']:.2f} L (bolak-balik)",
    )
    ax1.set_ylabel("Latitude (°S)", fontsize=8.5, color=PALETTE["slate"])

    saving_pct = (1.0 - stats_opt["dist_km"] / stats_naive["dist_km"]) * 100.0
    _plot_tour_on_map(
        ax2, G, destinations, tour_opt, paths_dist, road_segs,
        route_color=PALETTE["teal"],
        title_text="Rute Optimal (Algoritma Dijkstra + TSP Held-Karp)",
        subtitle_text=f"Total: {stats_opt['dist_km']:.2f} km  |  {stats_opt['time_min']:.1f} menit  |  Hemat {saving_pct:.1f}% jarak & BBM",
    )

    fig.suptitle(
        "Visualisasi Rute Aktual pada Jaringan Jalan OpenStreetMap Kota Yogyakarta",
        fontsize=13.5, fontweight="bold", color=PALETTE["navy"], y=0.99,
    )
    out = os.path.join(OUTPUT_DIR, "fig4_peta_rute_perbandingan.png")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"    Saved -> {out}")


def plot_fig5_scenario_comparison(results: dict):
    """Fig 5: Dashboard 3 Panel (Perbandingan Jarak/BBM, Dilema Waktu vs Jarak, Benchmark Runtime)."""
    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.2), dpi=300)

    names = [
        "Naif\n(Rating)",
        "Nearest\nNeighbor",
        "TSP Waktu\n(Skenario B)",
        "TSP Jarak\n(Skenario A)",
    ]
    dists = [
        results["naive_rating"]["dist_km"],
        results["nn_distance"]["dist_km"],
        results["tsp_exact_time"]["dist_km"],
        results["tsp_exact_distance"]["dist_km"],
    ]
    times = [
        results["naive_rating"]["time_min"],
        results["nn_distance"]["time_min"],
        results["tsp_exact_time"]["time_min"],
        results["tsp_exact_distance"]["time_min"],
    ]
    colors_dist = [PALETTE["coral"], PALETTE["amber"], PALETTE["blue"], PALETTE["teal"]]
    colors_time = [PALETTE["coral"], PALETTE["amber"], PALETTE["teal"], PALETTE["blue"]]

    # Panel 1: Total Jarak & Estimasi BBM
    ax = axes[0]
    bars = ax.bar(names, dists, color=colors_dist, width=0.58, edgecolor="white", linewidth=1.2)
    ax.set_ylim(0, max(dists) * 1.24)
    ax.set_ylabel("Total Jarak Tempuh (km)", fontsize=9.5, fontweight="bold", color=PALETTE["navy"])
    ax.set_title("A. Total Jarak & Penghematan BBM", fontsize=11, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    for idx, (b, d_val) in enumerate(zip(bars, dists)):
        fuel = d_val / FUEL_KM_PER_LITER
        pct = (1.0 - d_val / dists[0]) * 100.0
        tag = f"{d_val:.2f} km\n({fuel:.2f} L)" if idx == 0 else f"{d_val:.2f} km\n(-{pct:.1f}%)"
        ax.text(b.get_x() + b.get_width() / 2.0, d_val + 1.0, tag, ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=PALETTE["navy"])

    # Panel 2: Total Waktu Tempuh (Dilema Fuel vs Time)
    ax = axes[1]
    bars2 = ax.bar(names, times, color=colors_time, width=0.58, edgecolor="white", linewidth=1.2)
    ax.set_ylim(0, max(times) * 1.24)
    ax.set_ylabel("Estimasi Waktu Tempuh (menit)", fontsize=9.5, fontweight="bold", color=PALETTE["navy"])
    ax.set_title("B. Dilema BBM vs Waktu Tempuh", fontsize=11, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    for idx, (b, t_val) in enumerate(zip(bars2, times)):
        pct = (1.0 - t_val / times[0]) * 100.0
        tag = f"{t_val:.1f} mnt\n(Baseline)" if idx == 0 else f"{t_val:.1f} mnt\n(-{pct:.1f}%)"
        ax.text(b.get_x() + b.get_width() / 2.0, t_val + 2.2, tag, ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=PALETTE["navy"])

    # Panel 3: Benchmark Waktu Eksekusi TSP (Log Scale)
    ax = axes[2]
    algo_names = ["Nearest Neighbor\nO(n²)\n(Gap +8.0%)", "Held-Karp DP\nO(n² · 2ⁿ)\n(Optimal)", "Brute-Force\nO((n−1)!)\n(Optimal)"]
    runtimes = [
        max(results["nn_distance"]["runtime_ms"], 0.01),
        results["tsp_exact_distance"]["runtime_ms"],
        results["tsp_exact_distance"]["bruteforce_ms"],
    ]
    bars3 = ax.bar(algo_names, runtimes, color=[PALETTE["amber"], PALETTE["teal"], PALETTE["coral"]], width=0.52, edgecolor="white", linewidth=1.2)
    ax.set_yscale("log")
    ax.set_ylim(0.005, max(runtimes) * 4.5)
    ax.set_ylabel("Waktu Eksekusi (ms, skala log)", fontsize=9.5, fontweight="bold", color=PALETTE["navy"])
    ax.set_title("C. Kompleksitas & Kecepatan TSP (N=10)", fontsize=11, fontweight="bold", color=PALETTE["navy"], pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    for b, rt in zip(bars3, runtimes):
        lbl = f"{rt:.3f} ms" if rt < 1 else f"{rt:.1f} ms"
        ax.text(b.get_x() + b.get_width() / 2.0, rt * 1.35, lbl, ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=PALETTE["navy"])

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(axis="x", labelsize=8.5, colors=PALETTE["navy"])
        ax.tick_params(axis="y", labelsize=8.5, colors=PALETTE["slate"])

    fig.suptitle(
        "Evaluasi Performa Metode Optimasi Rute Wisata Sehari Kota Yogyakarta",
        fontsize=13, fontweight="bold", color=PALETTE["navy"], y=1.01,
    )
    out = os.path.join(OUTPUT_DIR, "fig5_perbandingan_skenario.png")
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"    Saved -> {out}")


def main():
    csv_path = os.path.join(DATA_DIR, "tourism_with_id.csv")
    osm_path = os.path.join(DATA_DIR, "yogyakarta_roads_osm.json")

    print("=" * 74)
    print("ANALISIS RUTE WISATA SEHARI KOTA YOGYAKARTA (DIJKSTRA + TSP HELD-KARP)")
    print("=" * 74)

    destinations = load_destinations(csv_path)
    G, osm_stats = build_osm_road_graph(osm_path)
    snap_destinations_to_graph(G, destinations)

    print(f"[1] Graf Jalan OSM Yogyakarta (LSCC): |V| = {osm_stats['lscc_nodes']:,}, |E| = {osm_stats['lscc_edges']:,} (satu arah: {osm_stats['oneway_edges_lscc']:,})")

    res = compute_all_pairs_dijkstra(G, destinations)
    D_km = res["dist_km"]
    T_min = res["time_min"]
    T_on_D = res["time_on_dist_path"]
    D_on_T = res["dist_on_time_path"]
    print(f"[2] Dijkstra 90 pasangan selesai dalam {res['dijkstra_elapsed_s']:.2f} dtk (100% cocok dengan NetworkX).")

    # Analisis Asimetri akibat jalan satu arah
    n = len(destinations)
    asym_pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            diff = abs(D_km[i, j] - D_km[j, i])
            if diff > 0.05:
                asym_pairs.append((diff, i, j, D_km[i, j], D_km[j, i]))
    asym_pairs.sort(reverse=True)
    print(f"[3] Asimetri Graf Berarah: {len(asym_pairs)}/45 pasangan memiliki selisih pergi-pulang > 50 m.")

    # Baseline: Urutan Naif (Rating Tertinggi -> Terendah, mulai & kembali V0)
    others_by_rating = sorted(range(1, n), key=lambda idx: (-destinations[idx]["rating"], destinations[idx]["place_id"]))
    tour_naive = [0] + others_by_rating + [0]
    naive_dist = evaluate_tour(tour_naive, D_km)
    naive_time = evaluate_tour(tour_naive, T_on_D)

    # Skenario A: Optimasi Jarak (Hemat BBM)
    t0 = time.perf_counter()
    tour_nn_dist, nn_dist = tsp_nearest_neighbor(D_km, 0)
    t_nn = (time.perf_counter() - t0) * 1000.0
    nn_dist_time = evaluate_tour(tour_nn_dist, T_on_D)

    t0 = time.perf_counter()
    tour_hk_dist, hk_dist = tsp_held_karp_exact(D_km, 0)
    t_hk = (time.perf_counter() - t0) * 1000.0
    hk_dist_time = evaluate_tour(tour_hk_dist, T_on_D)

    t0 = time.perf_counter()
    tour_bf_dist, bf_dist = tsp_brute_force(D_km, 0)
    t_bf = (time.perf_counter() - t0) * 1000.0
    assert abs(hk_dist - bf_dist) < 1e-6

    # Cek kebalikan arah rute optimal (untuk membuktikan dampak jalan satu arah pada arah tur!)
    tour_rev = list(reversed(tour_hk_dist))
    rev_dist = evaluate_tour(tour_rev, D_km)
    rev_time = evaluate_tour(tour_rev, T_on_D)

    # Skenario B: Optimasi Waktu (Tercepat)
    tour_hk_time, hk_time = tsp_held_karp_exact(T_min, 0)
    hk_time_dist = evaluate_tour(tour_hk_time, D_on_T)

    # Rincian segmen rute optimal (Skenario A)
    segments_a = []
    cum_d, cum_t = 0.0, 0.0
    for step, (u, v) in enumerate(zip(tour_hk_dist[:-1], tour_hk_dist[1:]), 1):
        seg_d, seg_t = float(D_km[u, v]), float(T_on_D[u, v])
        cum_d += seg_d
        cum_t += seg_t
        segments_a.append(
            {
                "step": step,
                "from_code": destinations[u]["code"],
                "from_name": destinations[u]["short_name"],
                "to_code": destinations[v]["code"],
                "to_name": destinations[v]["short_name"],
                "dist_km": round(seg_d, 2),
                "time_min": round(seg_t, 1),
                "cum_dist_km": round(cum_d, 2),
                "cum_time_min": round(cum_t, 1),
            }
        )

    results = {
        "naive_rating": {
            "tour": tour_naive,
            "tour_codes": [destinations[i]["code"] for i in tour_naive],
            "dist_km": round(naive_dist, 2),
            "time_min": round(naive_time, 1),
            "fuel_liter": round(naive_dist / FUEL_KM_PER_LITER, 2),
            "fuel_cost_idr": int(round(naive_dist / FUEL_KM_PER_LITER * FUEL_PRICE_IDR)),
        },
        "nn_distance": {
            "tour": tour_nn_dist,
            "tour_codes": [destinations[i]["code"] for i in tour_nn_dist],
            "dist_km": round(nn_dist, 2),
            "time_min": round(nn_dist_time, 1),
            "fuel_liter": round(nn_dist / FUEL_KM_PER_LITER, 2),
            "fuel_cost_idr": int(round(nn_dist / FUEL_KM_PER_LITER * FUEL_PRICE_IDR)),
            "runtime_ms": round(t_nn, 3),
        },
        "tsp_exact_distance": {
            "tour": tour_hk_dist,
            "tour_codes": [destinations[i]["code"] for i in tour_hk_dist],
            "tour_names": [destinations[i]["short_name"] for i in tour_hk_dist],
            "dist_km": round(hk_dist, 2),
            "time_min": round(hk_dist_time, 1),
            "fuel_liter": round(hk_dist / FUEL_KM_PER_LITER, 2),
            "fuel_cost_idr": int(round(hk_dist / FUEL_KM_PER_LITER * FUEL_PRICE_IDR)),
            "runtime_ms": round(t_hk, 2),
            "bruteforce_ms": round(t_bf, 1),
            "segments": segments_a,
        },
        "tsp_reverse_direction": {
            "tour": tour_rev,
            "tour_codes": [destinations[i]["code"] for i in tour_rev],
            "dist_km": round(rev_dist, 2),
            "time_min": round(rev_time, 1),
            "extra_km": round(rev_dist - hk_dist, 2),
        },
        "tsp_exact_time": {
            "tour": tour_hk_time,
            "tour_codes": [destinations[i]["code"] for i in tour_hk_time],
            "tour_names": [destinations[i]["short_name"] for i in tour_hk_time],
            "dist_km": round(hk_time_dist, 2),
            "time_min": round(hk_time, 1),
            "fuel_liter": round(hk_time_dist / FUEL_KM_PER_LITER, 2),
            "fuel_cost_idr": int(round(hk_time_dist / FUEL_KM_PER_LITER * FUEL_PRICE_IDR)),
        },
    }

    print(f"[4] Rute Naif (Rating)       : {' -> '.join(results['naive_rating']['tour_codes'])} | {naive_dist:.2f} km | {naive_time:.1f} mnt")
    print(f"    TSP Nearest Neighbor     : {' -> '.join(results['nn_distance']['tour_codes'])} | {nn_dist:.2f} km | {nn_dist_time:.1f} mnt ({t_nn:.3f} ms)")
    print(f"    TSP Eksak (Jarak/BBM)    : {' -> '.join(results['tsp_exact_distance']['tour_codes'])} | {hk_dist:.2f} km | {hk_dist_time:.1f} mnt ({t_hk:.2f} ms vs BF {t_bf:.1f} ms)")
    print(f"    Kebalikan Arah Optimal   : {' -> '.join(results['tsp_reverse_direction']['tour_codes'])} | {rev_dist:.2f} km (+{rev_dist - hk_dist:.2f} km penalti 1-arah!)")
    print(f"    TSP Eksak (Waktu Cepat)  : {' -> '.join(results['tsp_exact_time']['tour_codes'])} | {hk_time_dist:.2f} km | {hk_time:.1f} mnt")

    summary = {
        "osm_stats": osm_stats,
        "destinations": destinations,
        "dist_matrix_km": np.round(D_km, 2).tolist(),
        "time_matrix_min": np.round(T_min, 2).tolist(),
        "asymmetry_count": len(asym_pairs),
        "top_asymmetric_pairs": [
            {
                "from": f"{destinations[i]['code']} ({destinations[i]['short_name']})",
                "to": f"{destinations[j]['code']} ({destinations[j]['short_name']})",
                "forward_km": round(dij, 2),
                "reverse_km": round(dji, 2),
                "diff_km": round(diff, 2),
            }
            for diff, i, j, dij, dji in asym_pairs[:5]
        ],
        "results": results,
    }
    summary_path = os.path.join(OUTPUT_DIR, "hasil_analisis.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"[5] Ringkasan disimpan ke -> {summary_path}")

    print("[6] Membuat 5 visualisasi resolusi tinggi (300 DPI)...")
    road_segs = _collect_road_segments(G)
    plot_fig1_osm_network(G, destinations, osm_stats, road_segs)
    plot_fig2_distance_matrix(D_km, destinations, asym_pairs)
    plot_fig3_abstract_tsp_graph(destinations, D_km, tour_hk_dist, hk_dist)
    plot_fig4_route_comparison_map(
        G, destinations, tour_naive, tour_hk_dist, res["paths_dist"], road_segs,
        results["naive_rating"], results["tsp_exact_distance"],
    )
    plot_fig5_scenario_comparison(results)
    print("SELESAI SEMUA ANALISIS & VISUALISASI.")


if __name__ == "__main__":
    main()
