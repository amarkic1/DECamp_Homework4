import duckdb

# Replicate the dbt pipeline locally:
# stg_green/yellow → int_trips_unioned → int_trips → fct_trips → fct_monthly_zone_revenue
# Then count records in fct_monthly_zone_revenue

result = duckdb.sql("""
    WITH stg_green AS (
        SELECT
            VendorID AS vendor_id,
            lpep_pickup_datetime AS pickup_datetime,
            lpep_dropoff_datetime AS dropoff_datetime,
            PULocationID AS pickup_location_id,
            DOLocationID AS dropoff_location_id,
            passenger_count,
            trip_distance,
            trip_type,
            fare_amount,
            extra,
            mta_tax,
            tip_amount,
            tolls_amount,
            CAST(ehail_fee AS DOUBLE) AS ehail_fee,
            improvement_surcharge,
            total_amount,
            payment_type
        FROM read_csv('data/green_tripdata_20*.csv.gz', auto_detect=true)
        WHERE VendorID IS NOT NULL
    ),

    stg_yellow AS (
        SELECT
            VendorID AS vendor_id,
            tpep_pickup_datetime AS pickup_datetime,
            tpep_dropoff_datetime AS dropoff_datetime,
            PULocationID AS pickup_location_id,
            DOLocationID AS dropoff_location_id,
            passenger_count,
            trip_distance,
            fare_amount,
            extra,
            mta_tax,
            tip_amount,
            tolls_amount,
            improvement_surcharge,
            total_amount,
            payment_type
        FROM read_csv('data/yellow_tripdata_20*.csv.gz', auto_detect=true)
        WHERE VendorID IS NOT NULL
    ),

    int_trips_unioned AS (
        SELECT
            vendor_id, pickup_datetime, dropoff_datetime,
            pickup_location_id, dropoff_location_id,
            passenger_count, trip_distance, trip_type,
            fare_amount, extra, mta_tax, tip_amount, tolls_amount,
            ehail_fee, improvement_surcharge, total_amount, payment_type,
            'Green' AS service_type
        FROM stg_green
        UNION ALL
        SELECT
            vendor_id, pickup_datetime, dropoff_datetime,
            pickup_location_id, dropoff_location_id,
            passenger_count, trip_distance, 1 AS trip_type,
            fare_amount, extra, mta_tax, tip_amount, tolls_amount,
            0 AS ehail_fee, improvement_surcharge, total_amount, payment_type,
            'Yellow' AS service_type
        FROM stg_yellow
    ),

    int_trips AS (
        SELECT *,
            ROW_NUMBER() OVER (
                PARTITION BY vendor_id, pickup_datetime, pickup_location_id, service_type
                ORDER BY dropoff_datetime
            ) AS rn
        FROM int_trips_unioned
    ),

    zones AS (
        SELECT locationid AS location_id, borough, zone, service_zone
        FROM 'taxi_rides_ny/seeds/taxi_zone_lookup.csv'
    ),

    fct_trips AS (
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
            service_type,
            SUM(fare_amount) AS revenue_monthly_fare,
            SUM(extra) AS revenue_monthly_extra,
            SUM(mta_tax) AS revenue_monthly_mta_tax,
            SUM(tip_amount) AS revenue_monthly_tip_amount,
            SUM(tolls_amount) AS revenue_monthly_tolls_amount,
            SUM(ehail_fee) AS revenue_monthly_ehail_fee,
            SUM(improvement_surcharge) AS revenue_monthly_improvement_surcharge,
            SUM(total_amount) AS revenue_monthly_total_amount,
            COUNT(*) AS total_monthly_trips,
            AVG(passenger_count) AS avg_monthly_passenger_count,
            AVG(trip_distance) AS avg_monthly_trip_distance
        FROM fct_trips
        GROUP BY pickup_zone, revenue_month, service_type
    )

    SELECT COUNT(*) AS record_count
    FROM fct_monthly_zone_revenue
""").fetchone()[0]

print(f"Q3: Record count in fct_monthly_zone_revenue: {result:,}")
