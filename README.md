# K-Means Parallel Clustering Engine

A high-performance geospatial K-Means clustering engine built in C++, featuring a sequential CPU implementation and an OpenMP parallel implementation, with Python visualization tools.

Built as a final project for CS 3000 — Advanced Algorithms.

---

## Team

| Role | Contribution |
|---|---|
| Lead / Architect | C++ core engine, sequential CPU algorithm, integration |
| Parallel Computing | OpenMP parallel algorithm (`kmeans_parallel.cpp`) |
| Data | Real-world dataset, CSV pipeline (`data_cleaner.py`) |
| Visualization | Interactive cluster map and benchmark chart (Python) |

---

## Features

- **Sequential K-Means** — optimized Structure of Arrays (SoA) layout for cache efficiency
- **OpenMP Parallel K-Means** — multi-threaded assignment step with shared centroid accumulation
- **Smart CSV Importer** — quote-aware parser that auto-detects `LATITUDE`/`LONGITUDE` columns by header name
- **Interactive Map** — Folium-based dark-mode cluster map with per-cluster toggles and centroid markers
- **Live Benchmark Chart** — matplotlib chart that reads the most recent run's numbers from `output/benchmark.txt`, so the graphic always matches the latest run
- **Scaling Proof (Bonus)** — 1,000,000-point dataset in `bonus_1M_proof/` demonstrating where OpenMP starts winning

---

## Results

Tested on **1,583 geospatial points**, **5 clusters**, converged in **4 iterations**:

| Engine | Time (typical) |
|---|---|
| Sequential CPU | ~0.03 ms |
| OpenMP Parallel | ~3–6 ms |

OpenMP is slower at this scale due to thread creation overhead and a `#pragma omp critical` bottleneck on the centroid accumulation step. This is expected behavior — parallel speedup requires enough data to amortize the startup cost.

> Sub-millisecond timings fluctuate run-to-run because OS scheduling noise dominates the tiny workload. The **ratio** (CPU ~100× faster than parallel at this size) is what matters, not the exact digits.

### Bonus: 1,000,000-Point Scaling Proof

To prove OpenMP does pay off at scale, `bonus_1M_proof/` runs the same algorithm on a 1M-point dataset with an **optimized parallel kernel** (per-thread local accumulators instead of per-point critical sections):

| Engine | Time (1M points) |
|---|---|
| Sequential CPU | ~420 ms |
| OpenMP Parallel (optimized) | ~230 ms |

→ **~1.8× speedup** once the dataset is large enough for computation to outweigh thread overhead.

### Terminal Output
![Terminal Output](assets/terminal_output.png)

### Benchmark Chart
![Performance Comparison](assets/performance_comparison.png)

### Cluster Map
![Cluster Map Preview](assets/cluster_map_preview.png)

> The full interactive map is available as `output/cluster_map.html` after running — open it in any browser to toggle clusters, hover over centroids, and explore the data.

---

## Project Structure

```
├── main.cpp                      # Entry point — benchmarks both engines
├── GeospatialEngine.h            # Core data structures (GeospatialDataset, Centroids)
├── KMeansCPU.cpp                 # Sequential CPU K-Means
├── kmeans_parallel.cpp           # OpenMP parallel K-Means
├── CSVImporter.cpp               # Quote-aware CSV loader with header detection
├── CSVExporter.cpp               # Writes clustered output to CSV
├── MockDataGenerator.cpp         # Generates synthetic test data
├── Makefile                      # Build configuration
├── main.py                       # Interactive Folium cluster map generator
├── plot_performance.py           # Benchmark bar chart generator (reads output/benchmark.txt)
├── generate_dataset.py           # Generates the 1,583-point US coordinate dataset
├── data_cleaner.py               # Cleans and normalizes raw CSV input
├── TO_RUN.txt                    # Quick copy-paste command reference
├── output/                       # All runtime outputs land here (gitignored)
│   ├── final_clustered_output.csv
│   ├── cluster_map.html
│   ├── performance_comparison.png
│   └── benchmark.txt
├── bonus_1M_proof/               # 1,000,000-point scaling demonstration
│   ├── main_1M.cpp
│   ├── kmeans_parallel_optimized.cpp   # Local-accumulator optimization
│   ├── generate_1M_dataset.py
│   ├── plot_comparison.py
│   └── output/                         # 1M run outputs (gitignored)
└── assets/                       # README images (static)
```

---

## How to Run

Full copy-paste commands are in [`TO_RUN.txt`](TO_RUN.txt). Quick version:

### 1. Generate the dataset
```bash
python generate_dataset.py
```

### 2. Build the C++ Engine
```bash
g++ -std=c++17 -Wall -O3 -fopenmp main.cpp MockDataGenerator.cpp KMeansCPU.cpp kmeans_parallel.cpp CSVImporter.cpp CSVExporter.cpp -o engine
```
Or with Make: `make`

### 3. Run the Engine
```bash
./engine.exe
```
Outputs benchmark times to the terminal and writes `output/final_clustered_output.csv` + `output/benchmark.txt`.

### 4. Generate Visualizations
```bash
# Interactive cluster map
python main.py --input output/final_clustered_output.csv --output output/cluster_map.html

# Benchmark bar chart (reads live numbers from output/benchmark.txt)
python plot_performance.py
```

### 5. (Bonus) 1M-Point Scaling Proof
```bash
cd bonus_1M_proof
python generate_1M_dataset.py
g++ -std=c++17 -Wall -O3 -fopenmp main_1M.cpp KMeansCPU.cpp kmeans_parallel_optimized.cpp CSVImporter.cpp CSVExporter.cpp MockDataGenerator.cpp -o engine_1M
./engine_1M.exe
python plot_comparison.py
```

Install Python dependencies if needed:
```bash
pip install folium matplotlib
```

---

## Algorithm Overview

Each iteration of K-Means:
1. **Assignment** — every point is assigned to its nearest centroid (Euclidean distance)
2. **Update** — centroids are recomputed as the mean of all assigned points
3. **Convergence** — repeat until no point changes cluster

The OpenMP version parallelizes step 1 across all available CPU cores. The baseline parallel version uses a `#pragma omp critical` section to safely accumulate into shared centroid sums; the optimized 1M version replaces this with **per-thread local accumulators** that are reduced once at the end of each iteration — cutting the number of critical-section entries from N (one per point) to T (one per thread).

---

## Why is Parallel Slower at 1,583 Points?

This is a deliberate demonstration of **Amdahl's Law**. At 1,583 points:
- Thread creation and synchronization overhead (~3 ms) exceeds the actual computation (~0.03 ms)
- The `critical` section serializes the accumulation step, bottlenecking throughput

At 1,000,000 points (see `bonus_1M_proof/`), the parallel assignment loop dominates and OpenMP wins — ~1.8× faster than sequential.
