"""
Mengekspor data graf & lintasan jalan asli OpenStreetMap (disederhanakan presisi)
ke output/rute_web_data.json untuk simulator rute interaktif pada presentasi HTML.
"""

import json
import os
import analisis_rute_wisata_jogja as core

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# Bounding box peta SVG (1000 x 820 koordinat internal)
LON_MIN, LON_MAX = 110.340, 110.425
LAT_MIN, LAT_MAX = -7.838, -7.743
SVG_W, SVG_H = 1000.0, 820.0


def project(lat: float, lon: float) -> list[float]:
    x = (lon - LON_MIN) / (LON_MAX - LON_MIN) * SVG_W
    y = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * SVG_H
    return [round(x, 1), round(y, 1)]


def simplify_points(pts: list[list[float]], min_dist: float = 3.5) -> list[list[float]]:
    if len(pts) <= 2:
        return pts
    out = [pts[0]]
    for p in pts[1:-1]:
        dx = p[0] - out[-1][0]
        dy = p[1] - out[-1][1]
        if dx * dx + dy * dy >= min_dist * min_dist:
            out.append(p)
    out.append(pts[-1])
    return out


def main():
    dests = core.load_destinations(os.path.join(DATA_DIR, "tourism_with_id.csv"))
    G, osm_stats = core.build_osm_road_graph(os.path.join(DATA_DIR, "yogyakarta_roads_osm.json"))
    core.snap_destinations_to_graph(G, dests)
    res = core.compute_all_pairs_dijkstra(G, dests)

    with open(os.path.join(OUTPUT_DIR, "hasil_analisis.json"), encoding="utf-8") as f:
        summary = json.load(f)

    # Kumpulkan jaringan jalan arteri/utama untuk latar peta SVG yang bersih & ringan
    major_hw = {"motorway", "trunk", "primary", "secondary", "tertiary"}
    bg_two_way = []
    bg_one_way = []
    seen = set()
    for u, v, d in G.edges(data=True):
        if d["highway"] not in major_hw:
            continue
        p1 = project(G.nodes[u]["lat"], G.nodes[u]["lon"])
        p2 = project(G.nodes[v]["lat"], G.nodes[v]["lon"])
        if d["oneway"]:
            bg_one_way.append([p1[0], p1[1], p2[0], p2[1]])
        else:
            key = (u, v) if u < v else (v, u)
            if key in seen:
                continue
            seen.add(key)
            bg_two_way.append([p1[0], p1[1], p2[0], p2[1]])

    def extract_scenario_segments(tour, paths_dict, dist_mat, time_mat):
        segs = []
        for step, (u, v) in enumerate(zip(tour[:-1], tour[1:]), 1):
            node_path = paths_dict[(u, v)]
            pts = [project(G.nodes[n]["lat"], G.nodes[n]["lon"]) for n in node_path]
            pts = simplify_points(pts, min_dist=3.0)
            segs.append(
                {
                    "step": step,
                    "u": u,
                    "v": v,
                    "from": f"{dests[u]['code']} {dests[u]['short_name']}",
                    "to": f"{dests[v]['code']} {dests[v]['short_name']}",
                    "dist_km": round(float(dist_mat[u, v]), 2),
                    "time_min": round(float(time_mat[u, v]), 1),
                    "pts": pts,
                }
            )
        return segs

    r = summary["results"]
    scenarios = {
        "tsp_dist": {
            "label": "TSP Optimal — Hemat BBM (Skenario A)",
            "badge": "HEMAT 28,4% JARAK & BBM",
            "color": "#0F766E",
            "dist_km": r["tsp_exact_distance"]["dist_km"],
            "time_min": r["tsp_exact_distance"]["time_min"],
            "fuel_l": r["tsp_exact_distance"]["fuel_liter"],
            "cost_idr": r["tsp_exact_distance"]["fuel_cost_idr"],
            "tour": r["tsp_exact_distance"]["tour"],
            "segments": extract_scenario_segments(
                r["tsp_exact_distance"]["tour"], res["paths_dist"], res["dist_km"], res["time_on_dist_path"]
            ),
        },
        "tsp_time": {
            "label": "TSP Optimal — Rute Tercepat (Skenario B)",
            "badge": "HEMAT 36,2% WAKTU TEMPUH",
            "color": "#2563EB",
            "dist_km": r["tsp_exact_time"]["dist_km"],
            "time_min": r["tsp_exact_time"]["time_min"],
            "fuel_l": r["tsp_exact_time"]["fuel_liter"],
            "cost_idr": r["tsp_exact_time"]["fuel_cost_idr"],
            "tour": r["tsp_exact_time"]["tour"],
            "segments": extract_scenario_segments(
                r["tsp_exact_time"]["tour"], res["paths_time"], res["dist_on_time_path"], res["time_min"]
            ),
        },
        "naive": {
            "label": "Urutan Naif — Berdasarkan Rating Tertinggi",
            "badge": "BASELINE · BOLAK-BALIK",
            "color": "#DC2626",
            "dist_km": r["naive_rating"]["dist_km"],
            "time_min": r["naive_rating"]["time_min"],
            "fuel_l": r["naive_rating"]["fuel_liter"],
            "cost_idr": r["naive_rating"]["fuel_cost_idr"],
            "tour": r["naive_rating"]["tour"],
            "segments": extract_scenario_segments(
                r["naive_rating"]["tour"], res["paths_dist"], res["dist_km"], res["time_on_dist_path"]
            ),
        },
        "nn": {
            "label": "Heuristik Nearest Neighbor O(n²)",
            "badge": "GREEDY · GAP +8,0%",
            "color": "#D97706",
            "dist_km": r["nn_distance"]["dist_km"],
            "time_min": r["nn_distance"]["time_min"],
            "fuel_l": r["nn_distance"]["fuel_liter"],
            "cost_idr": r["nn_distance"]["fuel_cost_idr"],
            "tour": r["nn_distance"]["tour"],
            "segments": extract_scenario_segments(
                r["nn_distance"]["tour"], res["paths_dist"], res["dist_km"], res["time_on_dist_path"]
            ),
        },
        "reverse": {
            "label": "Kebalikan Arah Optimal (Searah Jarum Jam)",
            "badge": "PENALTI 1-ARAH +1,04 KM",
            "color": "#9333EA",
            "dist_km": r["tsp_reverse_direction"]["dist_km"],
            "time_min": r["tsp_reverse_direction"]["time_min"],
            "fuel_l": round(r["tsp_reverse_direction"]["dist_km"] / core.FUEL_KM_PER_LITER, 2),
            "cost_idr": int(round(r["tsp_reverse_direction"]["dist_km"] / core.FUEL_KM_PER_LITER * core.FUEL_PRICE_IDR)),
            "tour": r["tsp_reverse_direction"]["tour"],
            "segments": extract_scenario_segments(
                r["tsp_reverse_direction"]["tour"], res["paths_dist"], res["dist_km"], res["time_on_dist_path"]
            ),
        },
    }

    web_dests = []
    for d in dests:
        xy = project(d["snap_lat"], d["snap_lon"])
        web_dests.append(
            {
                "code": d["code"],
                "place_id": d["place_id"],
                "name": d["name"],
                "short": d["short_name"],
                "category": d["category"],
                "rating": d["rating"],
                "x": xy[0],
                "y": xy[1],
            }
        )

    payload = {
        "svg_w": SVG_W,
        "svg_h": SVG_H,
        "osm_stats": osm_stats,
        "destinations": web_dests,
        "dist_matrix": summary["dist_matrix_km"],
        "time_matrix": summary["time_matrix_min"],
        "bg_two_way": bg_two_way,
        "bg_one_way": bg_one_way,
        "scenarios": scenarios,
    }
    out_path = os.path.join(OUTPUT_DIR, "rute_web_data.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"), ensure_ascii=False)
    print(f"EXPORTED -> {out_path} ({os.path.getsize(out_path)/1024:.1f} KB, roads2={len(bg_two_way)}, roads1={len(bg_one_way)})")


if __name__ == "__main__":
    main()
