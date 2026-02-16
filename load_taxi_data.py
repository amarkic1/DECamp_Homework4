import os
import requests
from google.cloud import bigquery

# Configuration - update for own environment
PROJECT_ID = "your-gcp-project-id"  # TODO: update with GCP project ID
DATASET_ID = "de_zoomcamp"
BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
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

def load_parquet_to_bigquery(client, local_path, table_id):
    """Load a local parquet file into BigQuery (append mode)"""
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
    )

    print(f"Loading {local_path} into {table_id}...")
    with open(local_path, "rb") as f:
        load_job = client.load_table_from_file(f, table_id, job_config=job_config)
    load_job.result()  # Wait for completion
    print(f"Loaded {load_job.output_rows} rows into {table_id}")

def load_taxi_data(client, taxi_type, years, months):
    """Download and load parquet files for a given taxi type and date range"""
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{taxi_type}_tripdata"

    # Delete existing table to start fresh
    client.delete_table(table_id, not_found_ok=True)
    print(f"Cleared table {table_id}")

    for year in years:
        for month in months:
            filename = f"{taxi_type}_tripdata_{year}-{month:02d}.parquet"
            local_path = os.path.join(DATA_DIR, filename)
            url = f"{BASE_URL}/{filename}"

            # Download if not already downloaded
            if not os.path.exists(local_path):
                download_file(url, local_path)
            else:
                print(f"Already downloaded: {local_path}")

            # Load into BigQuery
            load_parquet_to_bigquery(client, local_path, table_id)

    # Print final row count
    table = client.get_table(table_id)
    print(f"\n{table_id}: {table.num_rows:,} total rows\n")

# Create data directory
os.makedirs(DATA_DIR, exist_ok=True)

client = bigquery.Client(project=PROJECT_ID)

# Green taxi: 2019-2020 (all 12 months each year)
print("=== Loading Green Taxi Data (2019-2020) ===")
load_taxi_data(client, "green", [2019, 2020], range(1, 13))

# Yellow taxi: 2019-2020 (all 12 months each year)
print("=== Loading Yellow Taxi Data (2019-2020) ===")
load_taxi_data(client, "yellow", [2019, 2020], range(1, 13))

# FHV: 2019 only (all 12 months)
print("=== Loading FHV Data (2019) ===")
load_taxi_data(client, "fhv", [2019], range(1, 13))

print("All data loaded into BigQuery.")
