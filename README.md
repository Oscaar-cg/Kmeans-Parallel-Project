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
- **Benchmark Chart** — matplotlib comparison of CPU vs parallel execution times

---

## Results

Tested on **1,583 geospatial points**, **5 clusters**, converged in **4 iterations**:

| Engine | Time |
|---|---|
| Sequential CPU | 0.0251 ms |
| OpenMP Parallel | 2.9457 ms |

OpenMP is slower at this scale due to thread creation overhead and a `#pragma omp critical` bottleneck on the centroid accumulation step. This is expected behavior — parallel speedup requires enough data to amortize the startup cost (typically 10,000+ points).

### Terminal Output
![Terminal Output](assets/terminal_output.png)

### Benchmark Chart
![Performance Comparison](assets/performance_comparison.png)

### Cluster Map
![Cluster Map Preview](assets/cluster_map_preview.png)

> The full interactive map is available as `cluster_map.html` — open it in any browser to toggle clusters, hover over centroids, and explore the data.

---

## Project Structure

```
├── main.cpp                  # Entry point — benchmarks both engines
├── GeospatialEngine.h        # Core data structures (GeospatialDataset, Centroids)
├── KMeansCPU.cpp             # Sequential CPU K-Means
├── kmeans_parallel.cpp       # OpenMP parallel K-Means
├── CSVImporter.cpp           # Quote-aware CSV loader with header detection
├── CSVExporter.cpp           # Writes clustered output to CSV
├── MockDataGenerator.cpp     # Generates synthetic test data
├── Makefile                  # Build configuration
├── main.py                   # Interactive Folium cluster map generator
├── plot_performance.py       # Benchmark bar chart generator
├── generate_dataset.py       # Generates the 1,583-point US coordinate dataset
├── data_cleaner.py           # Cleans and normalizes raw CSV input
├── sample.csv                # Input dataset (1,583 US coordinates)
├── final_clustered_output.csv# Engine output with ClusterID per point
├── cluster_map.html          # Interactive cluster map (open in browser)
└── performance_comparison.png# Benchmark chart
```

---

## How to Run

### 1. Build the C++ Engine

```bash
g++ -std=c++17 -Wall -O3 -fopenmp main.cpp MockDataGenerator.cpp KMeansCPU.cpp kmeans_parallel.cpp CSVImporter.cpp CSVExporter.cpp -o engine
```

Or with Make:
```bash
make
```

### 2. Run the Engine

```bash
./engine.exe
```

Outputs benchmark times to the terminal and writes `final_clustered_output.csv`.

### 3. Generate Visualizations

```bash
# Interactive cluster map
python main.py --input final_clustered_output.csv --output cluster_map.html

# Benchmark bar chart
python plot_performance.py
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

The OpenMP version parallelizes step 1 across all available CPU cores. Step 2 uses a `#pragma omp critical` section to safely accumulate into shared centroid sums.

---

## Why is Parallel Slower Here?

This is a deliberate demonstration of **Amdahl's Law**. At 1,583 points:
- Thread creation and synchronization overhead (~3 ms) exceeds the actual computation (~0.025 ms)
- The `critical` section serializes the accumulation step, bottlenecking throughput

At larger scales (100K+ points), the parallel assignment loop dominates and OpenMP wins.
