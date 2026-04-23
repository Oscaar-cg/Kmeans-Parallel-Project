"""
Plot K-Means benchmark: Sequential CPU vs OpenMP Parallel execution times.
Reads the live numbers written by engine.exe into output/benchmark.txt,
so the chart always matches the most recent run.
"""
import os
import sys
import matplotlib.pyplot as plt

BENCH_FILE = "output/benchmark.txt"

if not os.path.exists(BENCH_FILE):
    sys.exit(
        f"Could not find {BENCH_FILE}.\n"
        f"Run ./engine.exe first — it writes the benchmark numbers used by this chart."
    )

# Parse key=value lines from benchmark.txt
bench = {}
with open(BENCH_FILE) as f:
    for line in f:
        line = line.strip()
        if not line or "=" not in line:
            continue
        key, value = line.split("=", 1)
        bench[key.strip()] = value.strip()

cpu_time_ms      = float(bench["cpu_ms"])
parallel_time_ms = float(bench["parallel_ms"])
num_points       = int(bench.get("num_points", 0))
num_clusters     = int(bench.get("num_clusters", 0))
iterations       = int(bench.get("iterations", 0))

labels = ["Sequential CPU", "OpenMP Parallel"]
times  = [cpu_time_ms, parallel_time_ms]
colors = ["#00D4FF", "#FF6B35"]

fig, ax = plt.subplots(figsize=(8, 5))

bars = ax.bar(labels, times, color=colors, width=0.5, edgecolor="white", linewidth=0.8)

# Value labels on bars
for bar, t in zip(bars, times):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(times) * 0.01,
            f"{t:.4f} ms", ha="center", va="bottom", fontsize=13, fontweight="bold")

ax.set_ylabel("Execution Time (ms)", fontsize=12)
ax.set_title(f"K-Means Clustering Performance\n"
             f"{num_points:,} Points | {num_clusters} Clusters | {iterations} Iterations",
             fontsize=14)
ax.set_ylim(0, max(times) * 1.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.text(0.5, -0.15,
        "OpenMP overhead (thread creation, critical sections) dominates at small dataset sizes.\n"
        "Parallel speedup is expected at ~10,000+ data points.",
        ha="center", va="top", transform=ax.transAxes, fontsize=9, color="gray")

plt.tight_layout()
plt.savefig("output/performance_comparison.png", dpi=150, bbox_inches="tight")
print(f"Saved -> output/performance_comparison.png  (CPU {cpu_time_ms:.4f} ms vs Parallel {parallel_time_ms:.4f} ms)")
plt.close()
