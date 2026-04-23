CXX = g++
CXXFLAGS = -std=c++17 -Wall -O3 -fopenmp
TARGET = engine_1M
SRCS = main_1M.cpp KMeansCPU.cpp kmeans_parallel_optimized.cpp CSVImporter.cpp CSVExporter.cpp MockDataGenerator.cpp

$(TARGET): $(SRCS)
	$(CXX) $(CXXFLAGS) $(SRCS) -o $(TARGET)

clean:
	rm -f $(TARGET) final_1M_output.csv
