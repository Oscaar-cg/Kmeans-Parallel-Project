"""
Plot K-Means benchmark: Sequential CPU vs OpenMP Parallel execution times.
"""
import matplotlib.pyplot as plt

# Benchmark results from engine.exe (1,583 points, 5 clusters)
cpu_time_ms = 0.0251
parallel_time_ms = 2.9457

labels = ["Sequential CPU", "OpenMP Parallel"]
times = [cpu_time_ms, parallel_time_ms]
colors = ["#00D4FF", "#FF6B35"]

fig, ax = plt.subplots(figsize=(8, 5))

bars = ax.bar(labels, times, color=colors, width=0.5, edgecolor="white", linewidth=0.8)

# Add value labels on bars
for bar, t in zip(bars, times):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.03,
            f"{t:.4f} ms", ha="center", va="bottom", fontsize=13, fontweight="bold")

ax.set_ylabel("Execution Time (ms)", fontsize=12)
ax.set_title("K-Means Clustering Performance\n1,583 Points | 5 Clusters | 4 Iterations", fontsize=14)
ax.set_ylim(0, max(times) * 1.3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Add explanation note
ax.text(0.5, -0.15,
        "OpenMP overhead (thread creation, critical sections) dominates at small dataset sizes.\n"
        "Parallel speedup is expected at ~10,000+ data points.",
        ha="center", va="top", transform=ax.transAxes, fontsize=9, color="gray")

plt.tight_layout()
plt.savefig("assets/performance_comparison.png", dpi=150, bbox_inches="tight")
print("Saved -> assets/performance_comparison.png")
plt.close()
