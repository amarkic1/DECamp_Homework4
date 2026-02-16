import duckdb

# Total Green taxi trips in October 2019

result = duckdb.sql("""
    WITH stg_green AS (
        SELECT
            VendorID AS vendor_id,
            lpep_pickup_datetime AS pickup_datetime,
            lpep_dropoff_datetime AS dropoff_datetime,
            PULocationID AS pickup_location_id,
            DOLocationID AS dropoff_location_id,
            passenger_count, trip_distance, trip_type,
            fare_amount, extra, mta_tax, tip_amount, tolls_amount,
            ehail_fee, improvement_surcharge, total_amount, payment_type
        FROM read_csv('data/green_tripdata_20*.csv.gz', auto_detect=true)
        WHERE VendorID IS NOT NULL
    ),

    zones AS (
        SELECT locationid AS location_id, borough, zone, service_zone
        FROM 'taxi_rides_ny/seeds/taxi_zone_lookup.csv'
    ),

    int_trips AS (
        SELECT
            g.*,
            ROW_NUMBER() OVER (
                PARTITION BY vendor_id, pickup_datetime, pickup_location_id
                ORDER BY dropoff_datetime
            ) AS rn
        FROM stg_green g
    ),

    fct_green_trips AS (
        SELECT
            t.*,
            pz.zone AS pickup_zone
        FROM int_trips t
        LEFT JOIN zones pz ON t.pickup_location_id = pz.location_id
        WHERE t.rn = 1
    ),

    fct_monthly_zone_revenue AS (
        SELECT
            COALESCE(pickup_zone, 'Unknown Zone') AS pickup_zone,
            DATE_TRUNC('month', pickup_datetime) AS revenue_month,
            'Green' AS service_type,
            SUM(total_amount) AS revenue_monthly_total_amount,
            COUNT(*) AS total_monthly_trips
        FROM fct_green_trips
        GROUP BY pickup_zone, revenue_month
    )

    SELECT SUM(total_monthly_trips) AS total_trips
    FROM fct_monthly_zone_revenue
    WHERE revenue_month = '2019-10-01'
""").fetchone()[0]

print(f"Q5: Total Green taxi trips in October 2019: {result:,}")
