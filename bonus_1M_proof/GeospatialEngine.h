#pragma once
#include <vector>
#include <string> // Added for filename string

struct GeospatialDataset {
    int numPoints;
    std::vector<float> latitudes;
    std::vector<float> longitudes;
    std::vector<int> clusterIds;
};

struct Centroids {
    int k;
    std::vector<float> latitudes;
    std::vector<float> longitudes;
};

void initMockData(GeospatialDataset& data, Centroids& centroids, int numPoints, int k);
bool computeClustersCPU(GeospatialDataset& data, Centroids& centroids);
void exportToCSV(const GeospatialDataset& data, const std::string& filename);
bool computeClustersOpenMP(GeospatialDataset& data, Centroids& centroids);
bool loadRealData(GeospatialDataset& data, Centroids& centroids, const std::string& filename, int k);