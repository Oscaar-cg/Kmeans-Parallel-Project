#include "GeospatialEngine.h"
#include <omp.h>
#include <limits>

bool computeClustersOpenMP(GeospatialDataset& data, Centroids& centroids) {
    bool changed = false;

    std::vector<float> newLat(centroids.k, 0.0f);
    std::vector<float> newLon(centroids.k, 0.0f);
    std::vector<int> counts(centroids.k, 0);

    #pragma omp parallel for
    for (int i = 0; i < data.numPoints; ++i) {

        float minDistance = std::numeric_limits<float>::max();
        int bestCluster = 0;

        for (int j = 0; j < centroids.k; ++j) {
            float dLat = data.latitudes[i] - centroids.latitudes[j];
            float dLon = data.longitudes[i] - centroids.longitudes[j];
            float dist = dLat * dLat + dLon * dLon;

            if (dist < minDistance) {
                minDistance = dist;
                bestCluster = j;
            }
        }

        if (data.clusterIds[i] != bestCluster) {
            data.clusterIds[i] = bestCluster;
            changed = true;
        }

        #pragma omp critical
        {
            newLat[bestCluster] += data.latitudes[i];
            newLon[bestCluster] += data.longitudes[i];
            counts[bestCluster]++;
        }
    }

    for (int j = 0; j < centroids.k; ++j) {
        if (counts[j] > 0) {
            centroids.latitudes[j] = newLat[j] / counts[j];
            centroids.longitudes[j] = newLon[j] / counts[j];
        }
    }

    return changed;
}