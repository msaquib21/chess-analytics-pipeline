# Chess Analytics Pipeline

End-to-end data pipeline: Python + dlt > DuckDB > MySQL > Power BI.

## Project Structure
- etl/: ETL and dlt pipeline code
- db_migration/: DuckDB to MySQL loader
- dlt_config/: dlt config (no secrets)
- powerbi/: Power BI report
- data/: DuckDB and other local data (ignored by git)
