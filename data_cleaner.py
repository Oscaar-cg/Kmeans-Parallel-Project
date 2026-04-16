import pandas as pd

df = pd.read_csv(r"F:\Advanced Algorithms\Final_Project\sites_extended.csv")

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)
#auto detect a lat/lon column incase its called something else
lat_candidates = ['latitude', 'lat', 'y', 'y_coord', 'northing']
lon_candidates = ['longitude', 'lon', 'lng', 'long', 'x', 'x_coord', 'easting']

lat_col = None
lon_col = None

for col in df.columns:
    if col in lat_candidates:
        lat_col = col
    if col in lon_candidates:
        lon_col = col

#change detected column to longitude and latitude
if lat_col and lon_col:
    df = df[[lat_col, lon_col]]
    df = df.rename(columns={lat_col: 'latitude', lon_col: 'longitude'})
else:
    raise ValueError("No valid coordinate columns found")

#extract only those two columns from data
df = df[['latitude', 'longitude']]

#convert to numeric
df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')

#remove nulls
df = df.dropna(subset=['latitude', 'longitude'])

#convert to pure float list
coords = df[['latitude', 'longitude']].values.tolist()

#print(df.columns)
print(coords)
#print(df.dtypes)