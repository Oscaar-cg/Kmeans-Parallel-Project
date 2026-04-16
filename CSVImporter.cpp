#include "GeospatialEngine.h"
#include <fstream>
#include <sstream>
#include <iostream>
#include <string>
#include <random>

// Parse a single CSV row, respecting quoted fields that contain commas
static std::vector<std::string> parseCSVRow(const std::string& line) {
    std::vector<std::string> fields;
    std::string field;
    bool inQuotes = false;

    for (char c : line) {
        if (c == '"') {
            inQuotes = !inQuotes;
        } else if (c == ',' && !inQuotes) {
            fields.push_back(field);
            field.clear();
        } else {
            field += c;
        }
    }
    fields.push_back(field);
    return fields;
}

// Find column index by header name (case-insensitive)
static int findColumn(const std::vector<std::string>& headers, const std::string& target) {
    for (int i = 0; i < (int)headers.size(); ++i) {
        std::string h = headers[i];
        // Trim whitespace
        while (!h.empty() && (h.front() == ' ' || h.front() == '\t')) h.erase(h.begin());
        while (!h.empty() && (h.back() == ' ' || h.back() == '\t')) h.pop_back();
        // Case-insensitive compare
        if (h.size() == target.size()) {
            bool match = true;
            for (size_t j = 0; j < h.size(); ++j) {
                if (tolower(h[j]) != tolower(target[j])) { match = false; break; }
            }
            if (match) return i;
        }
    }
    return -1;
}

// Reads CSV and populates the engine using LATITUDE and LONGITUDE columns
bool loadRealData(GeospatialDataset& data, Centroids& centroids, const std::string& filename, int k) {
    std::ifstream file(filename);
    if (!file.is_open()) {
        std::cerr << "Error: Could not open " << filename << std::endl;
        return false;
    }

    // Reset data vectors for clean reload
    data.latitudes.clear();
    data.longitudes.clear();
    data.clusterIds.clear();

    std::string line;
    // 1. Parse the header row to find LATITUDE and LONGITUDE columns
    std::getline(file, line);
    std::vector<std::string> headers = parseCSVRow(line);

    int latIdx = findColumn(headers, "LATITUDE");
    int lonIdx = findColumn(headers, "LONGITUDE");

    if (latIdx < 0 || lonIdx < 0) {
        // Fallback: try lowercase variants
        latIdx = findColumn(headers, "latitude");
        lonIdx = findColumn(headers, "longitude");
    }

    if (latIdx < 0 || lonIdx < 0) {
        std::cerr << "Error: Could not find LATITUDE/LONGITUDE columns in " << filename << std::endl;
        return false;
    }

    int count = 0;

    // 2. Read line by line, extracting the correct columns
    while (std::getline(file, line)) {
        if (line.empty()) continue;
        std::vector<std::string> fields = parseCSVRow(line);

        if (latIdx < (int)fields.size() && lonIdx < (int)fields.size()) {
            try {
                float lat = std::stof(fields[latIdx]);
                float lon = std::stof(fields[lonIdx]);
                data.latitudes.push_back(lat);
                data.longitudes.push_back(lon);
                data.clusterIds.push_back(-1); // Unassigned initially
                count++;
            } catch (...) {
                // If there is a weird row, just silently skip it so the engine doesn't crash
            }
        }
    }

    data.numPoints = count;
    std::cout << "Successfully loaded " << count << " data points from " << filename << std::endl;

    // 3. Initialize centroids using random data points (k-means++ lite)
    centroids.k = k;
    centroids.latitudes.resize(k);
    centroids.longitudes.resize(k);

    std::mt19937 gen(1337);
    std::uniform_int_distribution<int> indexDist(0, count - 1);

    // Pick k distinct random data points as initial centroids
    std::vector<int> chosen;
    while ((int)chosen.size() < k) {
        int idx = indexDist(gen);
        bool duplicate = false;
        for (int c : chosen) { if (c == idx) { duplicate = true; break; } }
        if (!duplicate) chosen.push_back(idx);
    }
    for (int i = 0; i < k; ++i) {
        centroids.latitudes[i] = data.latitudes[chosen[i]];
        centroids.longitudes[i] = data.longitudes[chosen[i]];
    }

    return true;
}