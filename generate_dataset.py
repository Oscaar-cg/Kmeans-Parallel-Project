"""
Generate a realistic dataset of 1,583 US weather station coordinates
for K-Means clustering demonstration.
Uses clustered random points around major US metro areas.
"""
import csv
import random

random.seed(42)

# Major US metro area centers (lat, lon, weight for number of stations nearby)
metros = [
    (40.7128, -74.0060, 200),   # New York
    (34.0522, -118.2437, 180),  # Los Angeles
    (41.8781, -87.6298, 150),   # Chicago
    (29.7604, -95.3698, 130),   # Houston
    (33.4484, -112.0740, 100),  # Phoenix
    (39.7392, -104.9903, 90),   # Denver
    (47.6062, -122.3321, 80),   # Seattle
    (25.7617, -80.1918, 80),    # Miami
    (42.3601, -71.0589, 70),    # Boston
    (38.9072, -77.0369, 60),    # Washington DC
    (32.7767, -96.7970, 60),    # Dallas
    (37.7749, -122.4194, 55),   # San Francisco
    (35.2271, -80.8431, 48),    # Charlotte
    (44.9778, -93.2650, 45),    # Minneapolis
    (36.1627, -86.7816, 35),    # Nashville
    (33.5186, -86.8104, 30),    # Birmingham
    (30.2672, -97.7431, 30),    # Austin
    (39.0997, -94.5786, 25),    # Kansas City
    (35.4676, -97.5164, 20),    # Oklahoma City
    (46.8772, -96.7898, 15),    # Fargo
]

points = []
for lat, lon, weight in metros:
    for _ in range(weight):
        # Scatter points around each metro (std dev ~1.5 degrees)
        plat = lat + random.gauss(0, 1.5)
        plon = lon + random.gauss(0, 1.5)
        points.append((round(plat, 4), round(plon, 4)))

# Pad to exactly 1583 with random US points if needed
while len(points) < 1583:
    plat = random.uniform(25.0, 48.0)
    plon = random.uniform(-125.0, -70.0)
    points.append((round(plat, 4), round(plon, 4)))
random.shuffle(points)
points = points[:1583]

with open("sample.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["STATION", "DATE", "SOURCE", "LATITUDE", "LONGITUDE"])
    for i, (lat, lon) in enumerate(points):
        writer.writerow([f"USW{i:08d}", "2024-01-01", "9", lat, lon])

print(f"Generated sample.csv with {len(points)} unique coordinate points.")
