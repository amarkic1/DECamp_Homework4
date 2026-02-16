import os
import requests

# DataTalksClub Repo Data
BASE_URL = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download"
DATA_DIR = "data"

def download_file(url, local_path):
    """Download a file from URL to local path"""
    print(f"Downloading {url}...")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    with open(local_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"Downloaded to {local_path}")

os.makedirs(DATA_DIR, exist_ok=True)

# Green taxi: 2019-2020
for year in [2019, 2020]:
    for month in range(1, 13):
        filename = f"green_tripdata_{year}-{month:02d}.csv.gz"
        local_path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(local_path):
            download_file(f"{BASE_URL}/green/{filename}", local_path)
        else:
            print(f"Already downloaded: {local_path}")

# Yellow taxi: 2019-2020
for year in [2019, 2020]:
    for month in range(1, 13):
        filename = f"yellow_tripdata_{year}-{month:02d}.csv.gz"
        local_path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(local_path):
            download_file(f"{BASE_URL}/yellow/{filename}", local_path)
        else:
            print(f"Already downloaded: {local_path}")

# FHV: 2019
for month in range(1, 13):
    filename = f"fhv_tripdata_2019-{month:02d}.csv.gz"
    local_path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(local_path):
        download_file(f"{BASE_URL}/fhv/{filename}", local_path)
    else:
        print(f"Already downloaded: {local_path}")

print("\nAll files downloaded.")
