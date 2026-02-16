import duckdb

# Count records in stg_fhv_tripdata (FHV 2019, filtered where dispatching_base_num IS NOT NULL)

result = duckdb.sql("""
    SELECT COUNT(*) AS record_count
    FROM read_csv('data/fhv_tripdata_2019-*.csv.gz', auto_detect=true)
    WHERE dispatching_base_num IS NOT NULL
""").fetchone()[0]

print(f"Q6: Record count in stg_fhv_tripdata: {result:,}")
