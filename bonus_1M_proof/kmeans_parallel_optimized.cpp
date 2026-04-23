#include "GeospatialEngine.h"
#include <omp.h>
#include <limits>

// OPTIMIZED version of Oscar's OpenMP parallel K-Means.
//
// The original version used #pragma omp critical inside the loop,
// which forced all 10,000 threads to line up and take turns updating
// shared centroid sums — completely serializing that step.
//
// The fix: each thread keeps its OWN local copy of the accumulators.
// At the end, we merge all local copies with ONE critical section per thread
// (e.g. 8 merges instead of 10,000 lock acquisitions).
// This is called the "local accumulator" or "thread-private reduction" pattern.

bool computeClustersOpenMP_Optimized(GeospatialDataset& data, Centroids& centroids) {
    bool changed = false;

    std::vector<float> newLat(centroids.k, 0.0f);
    std::vector<float> newLon(centroids.k, 0.0f);
    std::vector<int>   counts(centroids.k, 0);

    #pragma omp parallel
    {
        // Each thread gets its own private accumulators
        std::vector<float> localLat(centroids.k, 0.0f);
        std::vector<float> localLon(centroids.k, 0.0f);
        std::vector<int>   localCounts(centroids.k, 0);

        // Parallel assignment step — no locking needed here
        #pragma omp for
        for (int i = 0; i < data.numPoints; ++i) {
            float minDistance = std::numeric_limits<float>::max();
            int bestCluster = 0;

            for (int j = 0; j < centroids.k; ++j) {
                float dLat = data.latitudes[i]  - centroids.latitudes[j];
                float dLon = data.longitudes[i] - centroids.longitudes[j];
                float dist = dLat * dLat + dLon * dLon;
                if (dist < minDistance) {
                    minDistance = dist;
                    bestCluster = j;
                }
            }

            if (data.clusterIds[i] != bestCluster) {
                data.clusterIds[i] = bestCluster;
                #pragma omp atomic write
                changed = true;
            }

            // Accumulate into thread-local storage — NO lock needed
            localLat[bestCluster]    += data.latitudes[i];
            localLon[bestCluster]    += data.longitudes[i];
            localCounts[bestCluster] += 1;
        }

        // Merge: ONE critical section per thread (e.g. 8 instead of 10,000)
        #pragma omp critical
        {
            for (int j = 0; j < centroids.k; ++j) {
                newLat[j]    += localLat[j];
                newLon[j]    += localLon[j];
                counts[j]    += localCounts[j];
            }
        }
    }

    // Update centroids
    for (int j = 0; j < centroids.k; ++j) {
        if (counts[j] > 0) {
            centroids.latitudes[j]  = newLat[j] / counts[j];
            centroids.longitudes[j] = newLon[j] / counts[j];
        }
    }

    return changed;
}
