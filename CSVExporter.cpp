#include "GeospatialEngine.h"
#include <fstream>
#include <iostream>

void exportToCSV(const GeospatialDataset& data, const std::string& filename) {
    std::ofstream outFile(filename);

    if (!outFile.is_open()) {
        std::cerr << "Error: Could not open file " << filename << " for writing." << std::endl;
        return;
    }

    // Write the CSV headers Priscilla will look for
    outFile << "Latitude,Longitude,ClusterID\n";

    // Loop through the SoA (Structure of Arrays) and write each row
    for (int i = 0; i < data.numPoints; ++i) {
        outFile << data.latitudes[i] << ","
                << data.longitudes[i] << ","
                << data.clusterIds[i] << "\n";
    }

    outFile.close();
    std::cout << "Successfully exported " << data.numPoints << " data points to " << filename << std::endl;
}