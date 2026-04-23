#include "GeospatialEngine.h"
#include <limits>

bool computeClustersCPU(GeospatialDataset& data, Centroids& centroids) {
    bool changed = false;
    std::vector<float> newLat(centroids.k, 0.0f);
    std::vector<float> newLon(centroids.k, 0.0f);
    std::vector<int> counts(centroids.k, 0);

    for (int i = 0; i < data.numPoints; ++i) {
        float minLat = data.latitudes[i];
        float minLon = data.longitudes[i];
        
        float minDistance = std::numeric_limits<float>::max();
        int bestCluster = 0;

        for (int j = 0; j < centroids.k; ++j) {
            float dLat = minLat - centroids.latitudes[j];
            float dLon = minLon - centroids.longitudes[j];
            float distSq = (dLat * dLat) + (dLon * dLon); 

            if (distSq < minDistance) {
                minDistance = distSq;
                bestCluster = j;
            }
        }

        if (data.clusterIds[i] != bestCluster) {
            data.clusterIds[i] = bestCluster;
            changed = true; 
        }

        newLat[bestCluster] += minLat;
        newLon[bestCluster] += minLon;
        counts[bestCluster]++;
    }

    for (int j = 0; j < centroids.k; ++j) {
        if (counts[j] > 0) {
            centroids.latitudes[j] = newLat[j] / counts[j];
            centroids.longitudes[j] = newLon[j] / counts[j];
        }
    }

    return changed;
}