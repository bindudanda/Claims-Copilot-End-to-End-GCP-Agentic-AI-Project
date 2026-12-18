"""Load the clean Palmetto Harbor Mutual tables into PostgreSQL or Azure SQL.

  pip install pandas pyarrow psycopg2-binary          # PostgreSQL
  pip install pandas pyarrow sqlalchemy pyodbc         # Azure SQL / SQL Server

  python load_data.py --target postgres --dsn "host=localhost dbname=phm user=postgres password=..."
  python load_data.py --target azuresql --odbc "Driver={ODBC Driver 18 for SQL Server};Server=tcp:<server>.database.windows.net,1433;Database=phm;Uid=...;Pwd=...;Encrypt=yes"

The SQLite file clean/claims.db is already loaded: open it with any SQLite tool, DBeaver, or
  python -c "import sqlite3; print(sqlite3.connect('clean/claims.db').execute('select count(*) from claim').fetchone())"
"""
import argparse, io, os, time
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PARQ = os.path.join(HERE, "..", "clean", "parquet")
# parents before children, so foreign keys are satisfied while loading
ORDER = ["fl_county","product","coverage_type","peril","policy_form","catastrophe_event","agency","agent","adjuster","insured","policy","risk_location","vehicle",
         "policy_coverage","policy_endorsement","premium_transaction","claim","claim_coverage","claim_reserve","claim_payment","claim_status_history","claim_note",
         "claim_party","document","claim_document","fraud_flag","subrogation"]

def frames():
    for t in ORDER:
        yield t, pd.read_parquet(os.path.join(PARQ, f"{t}.parquet"))

def load_postgres(dsn):
    import psycopg2
    con = psycopg2.connect(dsn); cur = con.cursor()
    cur.execute(open(os.path.join(HERE, "schema_postgres.sql")).read()); con.commit()
    for t, df in frames():
        t0 = time.time(); buf = io.StringIO(); df.to_csv(buf, index=False, header=False); buf.seek(0)
        cur.copy_expert(f"COPY phm.{t} ({','.join(df.columns)}) FROM STDIN WITH (FORMAT csv, NULL '')", buf); con.commit()
        print(f"{t:<22} {len(df):>9,} rows  {time.time()-t0:5.1f}s")
    con.close()

def load_azuresql(odbc):
    import pyodbc
    con = pyodbc.connect(odbc, autocommit=False); cur = con.cursor(); cur.fast_executemany = True
    for stmt in open(os.path.join(HERE, "schema_azuresql.sql")).read().split(";"):
        stmt = "\n".join(l for l in stmt.splitlines() if not l.strip().startswith("--")).strip()
        if stmt: cur.execute(stmt)
    con.commit()
    for t, df in frames():
        t0 = time.time(); df = df.astype(object).where(df.notna(), None)
        sql = f"INSERT INTO {t} ({','.join(df.columns)}) VALUES ({','.join('?' * len(df.columns))})"
        rows = list(df.itertuples(index=False, name=None))
        for i in range(0, len(rows), 50000): cur.executemany(sql, rows[i:i + 50000]); con.commit()
        print(f"{t:<22} {len(df):>9,} rows  {time.time()-t0:5.1f}s")
    con.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--target", choices=["postgres", "azuresql"], required=True); ap.add_argument("--dsn"); ap.add_argument("--odbc")
    a = ap.parse_args()
    load_postgres(a.dsn) if a.target == "postgres" else load_azuresql(a.odbc)
