#include "GeospatialEngine.h"
#include <iostream>
#include <chrono> 

int main() {
    int numClusters = 5;        
    int maxIterations = 100;

    GeospatialDataset data;
    Centroids centroids;

    std::cout << "Loading real artifact data..." << std::endl;
    if (!loadRealData(data, centroids, "sample.csv", numClusters)) {
        return 1; 
    }

    std::cout << "\nStarting CPU Engine..." << std::endl;
    
    auto startCPU = std::chrono::high_resolution_clock::now(); 
    
    int iterCPU = 0;
    bool notConverged = true;
    while (notConverged && iterCPU < maxIterations) {
        notConverged = computeClustersCPU(data, centroids);
        iterCPU++;
    }

    auto endCPU = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> cpuTime = endCPU - startCPU;

    std::cout << "CPU Clustering finished in " << iterCPU << " iterations." << std::endl;
    std::cout << "--> CPU Execution Time: " << cpuTime.count() << " ms\n" << std::endl;

    loadRealData(data, centroids, "sample.csv", numClusters);

    // --- 3. THE PARALLEL BENCHMARK (Oscar's Code) ---
    std::cout << "Starting Parallel Engine ..." << std::endl;
    auto startPar = std::chrono::high_resolution_clock::now(); 
    
    int iterPar = 0;
    bool notConvergedPar = true;
    while (notConvergedPar && iterPar < maxIterations) {
        notConvergedPar = computeClustersOpenMP(data, centroids); 
        iterPar++;
    }

    auto endPar = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> parTime = endPar - startPar;

    std::cout << "Parallel finished in " << iterPar << " iterations." << std::endl;
    std::cout << "--> Parallel Execution Time: " << parTime.count() << " ms\n" << std::endl;


    std::cout << "Writing output for visualization..." << std::endl;
    exportToCSV(data, "final_clustered_output.csv");

    return 0;
}