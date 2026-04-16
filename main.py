import argparse
import csv
import math
import os
import random
import sys
from collections import defaultdict


# ── Cluster color palette (5 clusters + overflow) ─────────────────────────────
CLUSTER_COLORS = [
    "#00D4FF",   # 0 – cyan
    "#FF6B35",   # 1 – orange
    "#7FFF00",   # 2 – chartreuse
    "#FF2D78",   # 3 – hot pink
    "#A78BFA",   # 4 – violet
    "#FFD700",   # 5 – gold (overflow)
    "#00FF9F",   # 6 – mint (overflow)
]

# ── Folium CircleMarker radius & opacity ──────────────────────────────────────
MARKER_RADIUS   = 3
MARKER_OPACITY  = 0.65
MARKER_WEIGHT   = 0   # no border


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def load_csv(path: str) -> list[dict]:
    rows = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({
                "lat": float(row["Latitude"]),
                "lon": float(row["Longitude"]),
                "cluster": int(row["ClusterID"]),
            })
    return rows


def compute_centroids(rows: list[dict]) -> dict:
    """Return {cluster_id: (mean_lat, mean_lon, count)}."""
    sums = defaultdict(lambda: [0.0, 0.0, 0])
    for r in rows:
        c = r["cluster"]
        sums[c][0] += r["lat"]
        sums[c][1] += r["lon"]
        sums[c][2] += 1
    return {c: (v[0]/v[2], v[1]/v[2], v[2]) for c, v in sums.items()}


def build_map(rows: list[dict], centroids: dict, sample_n: int | None) -> str:
    # Generate a self-contained HTML string with a Folium map.
    try:
        import folium
        from folium.plugins import HeatMap
    except ImportError:
        sys.exit(
            "    folium is not installed.\n"
            "    Run:  pip install folium"
        )

    # Optional down-sample for faster rendering
    display_rows = rows
    if sample_n and sample_n < len(rows):
        display_rows = random.sample(rows, sample_n)
        print(f"  Sampling {sample_n:,} of {len(rows):,} points for rendering.")

    # Map center = mean of all displayed points
    mean_lat = sum(r["lat"] for r in display_rows) / len(display_rows)
    mean_lon = sum(r["lon"] for r in display_rows) / len(display_rows)

    m = folium.Map(
        location=[mean_lat, mean_lon],
        zoom_start=2,
        tiles="CartoDB dark_matter",
        prefer_canvas=True,
    )

    # ── Plot points per cluster ────────────────────────────────────────────────
    cluster_ids = sorted({r["cluster"] for r in display_rows})
    for cid in cluster_ids:
        color = CLUSTER_COLORS[cid % len(CLUSTER_COLORS)]
        layer = folium.FeatureGroup(name=f"Cluster {cid}", show=True)
        for r in display_rows:
            if r["cluster"] != cid:
                continue
            folium.CircleMarker(
                location=[r["lat"], r["lon"]],
                radius=MARKER_RADIUS,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=MARKER_OPACITY,
                weight=MARKER_WEIGHT,
                tooltip=f"Cluster {cid}  |  ({r['lat']:.4f}, {r['lon']:.4f})",
            ).add_to(layer)
        layer.add_to(m)

    # ── Centroid markers ───────────────────────────────────────────────────────
    centroid_layer = folium.FeatureGroup(name="Centroids", show=True)
    for cid, (clat, clon, count) in centroids.items():
        color = CLUSTER_COLORS[cid % len(CLUSTER_COLORS)]
        folium.Marker(
            location=[clat, clon],
            icon=folium.DivIcon(
                html=f"""
                <div style="
                    width:22px; height:22px;
                    background:{color};
                    border:3px solid #fff;
                    border-radius:50%;
                    box-shadow: 0 0 10px {color};
                    display:flex; align-items:center; justify-content:center;
                    font-size:10px; font-weight:bold; color:#000;
                ">{cid}</div>""",
                icon_size=(22, 22),
                icon_anchor=(11, 11),
            ),
            tooltip=f"Centroid {cid} | {count:,} pts | ({clat:.3f}, {clon:.3f})",
        ).add_to(centroid_layer)
    centroid_layer.add_to(m)

    # ── Layer control ──────────────────────────────────────────────────────────
    folium.LayerControl(collapsed=False).add_to(m)

    # ── Stats legend (injected HTML) ───────────────────────────────────────────
    legend_rows_html = ""
    total = len(rows)
    for cid in sorted(centroids.keys()):
        clat, clon, count = centroids[cid]
        color = CLUSTER_COLORS[cid % len(CLUSTER_COLORS)]
        pct = count / total * 100
        legend_rows_html += f"""
        <tr>
          <td><span style="display:inline-block;width:12px;height:12px;
              border-radius:50%;background:{color};
              box-shadow:0 0 6px {color};"></span></td>
          <td style="padding:0 8px;">Cluster {cid}</td>
          <td style="text-align:right;">{count:,}</td>
          <td style="text-align:right;padding-left:8px;">{pct:.1f}%</td>
          <td style="padding-left:12px;font-size:10px;color:#999;">
              ({clat:.2f}, {clon:.2f})</td>
        </tr>"""

    legend_html = f"""
    <div id="map-legend" style="
        position: fixed;
        bottom: 30px; left: 30px;
        z-index: 9999;
        background: rgba(10,10,20,0.88);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 12px;
        padding: 16px 20px;
        font-family: 'JetBrains Mono', 'Fira Code', monospace;
        font-size: 12px;
        color: #e0e0e0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.6);
        min-width: 340px;
    ">
      <div style="font-size:14px;font-weight:700;letter-spacing:0.08em;
                  color:#fff;margin-bottom:12px;border-bottom:1px solid rgba(255,255,255,0.15);
                  padding-bottom:8px;">
        K-MEANS CLUSTER MAP
      </div>
      <table style="border-collapse:collapse;width:100%;">
        <thead>
          <tr style="color:#888;font-size:10px;letter-spacing:0.05em;">
            <th></th>
            <th style="text-align:left;padding:0 8px;">CLUSTER</th>
            <th style="text-align:right;">POINTS</th>
            <th style="text-align:right;padding-left:8px;">SHARE</th>
            <th style="text-align:left;padding-left:12px;">CENTROID</th>
          </tr>
        </thead>
        <tbody>{legend_rows_html}</tbody>
      </table>
      <div style="margin-top:10px;padding-top:8px;
                  border-top:1px solid rgba(255,255,255,0.1);
                  color:#666;font-size:10px;">
        Total: {total:,} points &nbsp;·&nbsp; Rendered: {len(display_rows):,}
        {"&nbsp;·&nbsp; (sampled)" if sample_n and sample_n < len(rows) else ""}
      </div>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    return m._repr_html_()


def main():
    parser = argparse.ArgumentParser(description="K-Means Cluster Map Visualizer")
    parser.add_argument("--input",  default="mock_output.csv", help="Path to CSV file") #will be changed to final data
    parser.add_argument("--output", default="cluster_map.html", help="Output HTML file")
    parser.add_argument("--sample", type=int, default=None,
                        help="Max points to render (default: all). Use ~20000 for speed.")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        sys.exit(f"Input file not found: {args.input}")

    print(f"Loading {args.input} ...")
    rows = load_csv(args.input)
    print(f"    {len(rows):,} points loaded.")

    print("Computing centroids ...")
    centroids = compute_centroids(rows)
    for cid, (lat, lon, count) in sorted(centroids.items()):
        print(f"    Cluster {cid}: {count:,} pts  centroid=({lat:.4f}, {lon:.4f})")

    print("Building map ...")
    html = build_map(rows, centroids, args.sample)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\nMap saved -> {args.output}")
    print(f"    Open in any browser to explore.")


if __name__ == "__main__":
    main()