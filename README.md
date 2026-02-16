## Data Setup

Download script is in download_data.py — downloads 60 CSV.gz files from the DataTalksClub repo (Green 2019-2020, Yellow 2019-2020, FHV 2019) into data/.

Source: https://github.com/DataTalksClub/nyc-tlc-data/releases

For BigQuery: load_taxi_data.py uploads directly to BigQuery (update PROJECT_ID first).

## dbt Project

dbt project is in taxi_rides_ny/ — models follow the course structure.

Build commands (run in dbt Cloud):
```
dbt deps
dbt seed --target prod
dbt build --target prod
```

## Local Verification (DuckDB)

Each question was verified locally with DuckDB — see question_3.py through question_6.py.

---

1. **int_trips_unioned only** — `dbt run --select int_trips_unioned` builds only the selected model. Without the `+` prefix (like `+int_trips_unioned`), dbt does not automatically build upstream dependencies. The `+` selector is required to include parent models.

---

2. **dbt will fail the test, returning a non-zero exit code** — The `accepted_values` test checks that all values in the `payment_type` column are within the configured list `[1, 2, 3, 4, 5]`. When `6` appears in the data, the test finds rows that would violate the constraint and fail. dbt tests run against the current state of the data regardless of whether the model changed.

---

3. 12,184 records

Code is in question_3.py

```sql
SELECT COUNT(*) FROM fct_monthly_zone_revenue;
```

The model groups fct_trips by (pickup_zone, revenue_month, service_type).

---

4. **East Harlem North** — highest total revenue for Green taxis in 2020 with $1,817,030.75.

Code is in question_4.py

```sql
SELECT pickup_zone, SUM(revenue_monthly_total_amount) AS total_revenue
FROM fct_monthly_zone_revenue
WHERE service_type = 'Green'
  AND revenue_month >= '2020-01-01' AND revenue_month < '2021-01-01'
GROUP BY pickup_zone
ORDER BY total_revenue DESC
LIMIT 5;
```

Top 5 zones:
1. East Harlem North: $1,817,030.75
2. East Harlem South: $1,653,090.31
3. Central Harlem: $1,097,145.82
4. Washington Heights South: $879,780.00
5. Morningside Heights: $764,428.84

---

5. 384,624 trips

Code is in question_5.py

```sql
SELECT SUM(total_monthly_trips) AS total_trips
FROM fct_monthly_zone_revenue
WHERE service_type = 'Green' AND revenue_month = '2019-10-01';
```

---

6. 43,244,693 records

Code is in question_6.py

The staging model is in taxi_rides_ny/models/staging/stg_fhv_tripdata.sql. It filters out records where `dispatching_base_num IS NULL` and renames fields (PUlocationID → pickup_location_id, DOlocationID → dropoff_location_id).

```sql
SELECT COUNT(*) FROM stg_fhv_tripdata;
```
