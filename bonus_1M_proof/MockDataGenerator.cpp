#include "GeospatialEngine.h"
#include <random>

void initMockData(GeospatialDataset& data, Centroids& centroids, int numPoints, int k) {
    data.numPoints = numPoints;
    data.latitudes.resize(numPoints);
    data.longitudes.resize(numPoints);
    data.clusterIds.resize(numPoints, -1); // Unassigned

    centroids.k = k;
    centroids.latitudes.resize(k);
    centroids.longitudes.resize(k);

    std::mt19937 gen(1337); // Fixed seed for reproducible testing
    std::uniform_real_distribution<float> coordDist(-90.0f, 90.0f);

    for (int i = 0; i < numPoints; ++i) {
        data.latitudes[i] = coordDist(gen);
        data.longitudes[i] = coordDist(gen);
    }

    for (int i = 0; i < k; ++i) {
        centroids.latitudes[i] = coordDist(gen);
        centroids.longitudes[i] = coordDist(gen);
    }
}