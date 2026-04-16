# 1. Variables
CXX = g++
CXXFLAGS = -std=c++17 -Wall -O3 -fopenmp
TARGET = engine
SRCS = main.cpp MockDataGenerator.cpp KMeansCPU.cpp kmeans_parallel.cpp CSVImporter.cpp CSVExporter.cpp

# 2. The Main Build Target
$(TARGET): $(SRCS)
	$(CXX) $(CXXFLAGS) $(SRCS) -o $(TARGET)

# 3. Cleanup Command
clean:
	rm -f $(TARGET) mock_output.csv