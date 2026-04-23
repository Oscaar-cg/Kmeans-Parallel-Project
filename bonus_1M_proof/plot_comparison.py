"""
Side-by-side comparison: 1,583 points (original) vs 1,000,000 points (proof).
Shows how OpenMP goes from slower to faster as dataset grows.
"""
import matplotlib.pyplot as plt
import numpy as np

# Results
labels = ["Sequential CPU", "OpenMP Parallel"]

times_small = [0.0251, 2.9457]   # 1,583 points
times_large = [426.117, 233.427]  # 1,000,000 points

x = np.arange(len(labels))
width = 0.35

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))
fig.suptitle("OpenMP: Small Dataset vs Large Dataset", fontsize=15, fontweight="bold")

colors = ["#00D4FF", "#FF6B35"]

# Left chart — 1,583 points
bars1 = ax1.bar(x, times_small, width=0.5, color=colors, edgecolor="white")
ax1.set_title("1,583 Points\n(original dataset)", fontsize=12)
ax1.set_ylabel("Execution Time (ms)")
ax1.set_xticks(x)
ax1.set_xticklabels(labels)
ax1.set_ylim(0, max(times_small) * 1.3)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
for bar, t in zip(bars1, times_small):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
             f"{t} ms", ha="center", va="bottom", fontweight="bold", fontsize=11)
ax1.text(0.5, -0.18, "OpenMP is 117x SLOWER\n(thread overhead dominates)",
         ha="center", transform=ax1.transAxes, fontsize=9, color="#CC3333")

# Right chart — 1,000,000 points
bars2 = ax2.bar(x, times_large, width=0.5, color=colors, edgecolor="white")
ax2.set_title("1,000,000 Points\n(scaling proof)", fontsize=12)
ax2.set_ylabel("Execution Time (ms)")
ax2.set_xticks(x)
ax2.set_xticklabels(labels)
ax2.set_ylim(0, max(times_large) * 1.3)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
for bar, t in zip(bars2, times_large):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3,
             f"{t:.1f} ms", ha="center", va="bottom", fontweight="bold", fontsize=11)
ax2.text(0.5, -0.18, "OpenMP is 1.83x FASTER\n(computation outweighs overhead)",
         ha="center", transform=ax2.transAxes, fontsize=9, color="#228822")

plt.tight_layout()
plt.savefig("output/scaling_comparison.png", dpi=150, bbox_inches="tight")
print("Saved -> output/scaling_comparison.png")
plt.close()
