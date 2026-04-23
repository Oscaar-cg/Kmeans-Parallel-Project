"""
Generate a 1,000,000 point US weather station coordinate dataset.
"""
import csv
import random

random.seed(99)

metros = [
    (40.7128, -74.0060, 1300),
    (34.0522, -118.2437, 1100),
    (41.8781, -87.6298, 950),
    (29.7604, -95.3698, 800),
    (33.4484, -112.0740, 650),
    (39.7392, -104.9903, 550),
    (47.6062, -122.3321, 500),
    (25.7617, -80.1918, 500),
    (42.3601, -71.0589, 450),
    (38.9072, -77.0369, 400),
    (32.7767, -96.7970, 380),
    (37.7749, -122.4194, 350),
    (35.2271, -80.8431, 300),
    (44.9778, -93.2650, 280),
    (36.1627, -86.7816, 220),
    (33.5186, -86.8104, 200),
    (30.2672, -97.7431, 200),
    (39.0997, -94.5786, 160),
    (35.4676, -97.5164, 130),
    (46.8772, -96.7898, 100),
]

points = []
for lat, lon, weight in metros:
    for _ in range(weight):
        plat = lat + random.gauss(0, 1.5)
        plon = lon + random.gauss(0, 1.5)
        points.append((round(plat, 4), round(plon, 4)))

TARGET = 1000000
while len(points) < TARGET:
    plat = random.uniform(25.0, 48.0)
    plon = random.uniform(-125.0, -70.0)
    points.append((round(plat, 4), round(plon, 4)))
random.shuffle(points)
points = points[:TARGET]

with open("sample_1M.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["STATION", "DATE", "SOURCE", "LATITUDE", "LONGITUDE"])
    for i, (lat, lon) in enumerate(points):
        writer.writerow([f"USW{i:08d}", "2024-01-01", "9", lat, lon])

print(f"Generated sample_1M.csv with {len(points)} coordinate points.")
