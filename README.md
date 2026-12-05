# Toll Plaza FASTag Pipeline

Personal project: extracts plaza-level monthly FASTag data from a public IHMCL PDF,
models it in MySQL and validates a copy in Google BigQuery.

## Flow
PDF -> extract.py -> load.py -> MySQL staging -> star schema -> checks

load.py also writes curated Parquet -> manual upload -> BigQuery

## Data
- 921 plaza entries, April 2023 to January 2024, 9,210 rows
- Monthly summaries, not individual transactions
- Source: https://ihmcl.co.in/wp-content/uploads/2024/02/Monthly-ETC-FASTag-Transaction-Data-1.pdf

## Schema
```mermaid
erDiagram
    dim_state ||--o{ dim_plaza : contains
    dim_plaza ||--o{ fact_toll : reports
    dim_month ||--o{ fact_toll : covers
```
One fact row is one plaza for one month.

## Project structure
- `src/extract.py`: extracts and reshapes the PDF tables
- `src/load.py`: maps state values, loads staging and writes Parquet
- `src/run_pipeline.py`: runs extraction, loading, schema build and checks
- `sql/01_star_schema.sql`: builds dimension and fact tables
- `sql/02_quality_and_analysis.sql`: quality and analytical queries
- `sql/03_incremental_load.sql`: upserts staging data into existing tables
- `bigquery/queries.sql`: validation and state share queries

## How to run
1. `pip install -r requirements.txt`
2. In MySQL 8: `CREATE DATABASE toll CHARACTER SET utf8mb4;`
3. Save the PDF as `data/fastag.pdf`
4. `python src/run_pipeline.py` (connects as `root` on `127.0.0.1:3306`)
5. Run `sql/02_quality_and_analysis.sql`
6. Optional: upload `data/toll_curated.parquet` to BigQuery as `toll.toll_curated`
   and run `bigquery/queries.sql`

To upsert without rebuilding: run `python src/load.py`, then
`sql/03_incremental_load.sql` (requires the star schema to exist).

## Data quality
- 391 missing counts and 391 missing amounts kept as NULL
- Fixed a parser issue that dropped one decimal amount
- Inconsistent state values mapped using a manual lookup
- Pipeline fails on row count or transaction total mismatch, or negative values
- BigQuery row count and totals match MySQL

## Findings
- Uttar Pradesh (12.7%), Rajasthan (10.3%) and Gujarat (9.1%) lead by amount
- Top five states: about 48.7% of the amount in this dataset
- Highest plaza total: Bharthana, Gujarat
- 845 plazas with all 10 months: monthly change from -5.4% to +9.9%

## Limits
- The main pipeline does a full rebuild; the upsert script is run manually
- The upsert script does not delete rows that disappear from the source
- Extraction and loading assume this PDF's 10-month layout
- No scheduling
- BigQuery upload is manual (Sandbox tables expire after 60 days)

## Testing and run history
- Parser unit tests: `pip install pytest`, then `python -m pytest`
- `pipeline_runs` records each run that reaches the data checks, with row count and status