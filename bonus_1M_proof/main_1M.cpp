#include "GeospatialEngine.h"
#include <iostream>
#include <chrono>
#include <omp.h>

// Forward declarations
bool computeClustersCPU(GeospatialDataset& data, Centroids& centroids);
bool computeClustersOpenMP_Optimized(GeospatialDataset& data, Centroids& centroids);

int main() {
    int numClusters  = 5;
    int maxIterations = 100;

    GeospatialDataset data;
    Centroids centroids;

    std::cout << "=== BONUS PROOF: 1,000,000 Points ===" << std::endl;
    std::cout << "OpenMP threads available: " << omp_get_max_threads() << std::endl;
    std::cout << "Loading 1,000,000 data points..." << std::endl;
    if (!loadRealData(data, centroids, "sample_1M.csv", numClusters)) {
        return 1;
    }

    // --- Sequential CPU ---
    std::cout << "\nStarting Sequential CPU Engine..." << std::endl;
    auto startCPU = std::chrono::high_resolution_clock::now();
    int iterCPU = 0;
    bool notConverged = true;
    while (notConverged && iterCPU < maxIterations) {
        notConverged = computeClustersCPU(data, centroids);
        iterCPU++;
    }
    auto endCPU = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> cpuTime = endCPU - startCPU;
    std::cout << "CPU finished in " << iterCPU << " iterations." << std::endl;
    std::cout << "--> CPU Execution Time: " << cpuTime.count() << " ms" << std::endl;

    // Reload for fair comparison
    loadRealData(data, centroids, "sample_1M.csv", numClusters);

    // --- Optimized OpenMP ---
    std::cout << "\nStarting Optimized Parallel Engine (local accumulators)..." << std::endl;
    auto startPar = std::chrono::high_resolution_clock::now();
    int iterPar = 0;
    bool notConvergedPar = true;
    while (notConvergedPar && iterPar < maxIterations) {
        notConvergedPar = computeClustersOpenMP_Optimized(data, centroids);
        iterPar++;
    }
    auto endPar = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> parTime = endPar - startPar;
    std::cout << "Parallel finished in " << iterPar << " iterations." << std::endl;
    std::cout << "--> Optimized Parallel Execution Time: " << parTime.count() << " ms" << std::endl;

    std::cout << "\n=== RESULT ===" << std::endl;
    if (parTime < cpuTime) {
        std::cout << "Parallel is FASTER by " << cpuTime.count() / parTime.count()
                  << "x at 1,000,000 points!" << std::endl;
    } else {
        std::cout << "CPU is still faster — need an even larger dataset." << std::endl;
    }

    exportToCSV(data, "output/final_1M_output.csv");
    return 0;
}
