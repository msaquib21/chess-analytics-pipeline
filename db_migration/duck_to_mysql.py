import duckdb
import mysql.connector
import pandas as pd
import math


# ---------- FIX NaN / NULL conversion ----------
def fix_nan(value):
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    return value
# -------------------------------------------------


# ---------- CONFIG -------------------
DUCKDB_PATH = r"C:\Users\Mohammad1.Saquib\chess\chess_pipeline.duckdb"

MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "Books@786",
    "database": "chess_pipeline"
}
# -------------------------------------


# Connect to DuckDB
duck_con = duckdb.connect(DUCKDB_PATH)

# Connect to MySQL
mysql_con = mysql.connector.connect(**MYSQL_CONFIG)
mysql_cur = mysql_con.cursor()


# Correct schema discovered earlier
schema = "chess_players_games_data"

# Fetch all tables from this schema
tables = duck_con.execute(f"""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = '{schema}';
""").fetchall()

print("Tables found:", tables)


# Loop through each table
for (table,) in tables:
    print(f"\nMigrating table: {schema}.{table}")

    # Load DuckDB table into DataFrame
    df = duck_con.execute(f"SELECT * FROM {schema}.{table}").fetchdf()

    # ----- Create MySQL Table -----
    cols = []
    for col, dtype in zip(df.columns, df.dtypes):
        if "int" in str(dtype):
            mysql_type = "INT"
        elif "float" in str(dtype):
            mysql_type = "DOUBLE"
        elif "datetime" in str(dtype):
            mysql_type = "DATETIME"
        else:
            mysql_type = "TEXT"
        cols.append(f"`{col}` {mysql_type}")

    create_sql = f"CREATE TABLE IF NOT EXISTS `{table}` ({', '.join(cols)});"
    mysql_cur.execute(create_sql)

    # ----- Insert Rows -----
    placeholders = ", ".join(["%s"] * len(df.columns))
    insert_sql = f"INSERT INTO `{table}` VALUES ({placeholders})"

    for row in df.itertuples(index=False, name=None):
        clean_row = tuple(fix_nan(v) for v in row)
        mysql_cur.execute(insert_sql, clean_row)

    mysql_con.commit()
    print(f"Table {table} migrated successfully!")


print("\nMigration completed!")

mysql_cur.close()
mysql_con.close()
duck_con.close()
