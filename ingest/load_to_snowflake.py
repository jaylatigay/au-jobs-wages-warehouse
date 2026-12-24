"""Upload the NDJSON files in data/landing to a Snowflake stage and COPY them into RAW.


Each run is a full refresh per table: the files hold the full history, so the
table is emptied and reloaded in one transaction. Running it twice gives the
same result as running it once.
"""
import os
from pathlib import Path

import snowflake.connector
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent # the root of the project, e.g. C:\Users\jayla\Desktop\au-jobs-wages-warehouse
LANDING_DIR = ROOT / "data" / "landing" # the folder where the ndjson files will be stored
STAGE = "@RAW.LANDING_STAGE" # the Snowflake stage where the ndjson files will be uploaded

def connect():
    load_dotenv(ROOT / ".env") # load the environment variables from .env
    return snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["LOADER_USER"],
        role=os.environ["LOADER_ROLE"],
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database=os.environ["SNOWFLAKE_DATABASE"],
        schema="RAW",
        authenticator="SNOWFLAKE_JWT",
        private_key_file=os.environ["LOADER_PRIVATE_KEY_PATH"],
        private_key_file_pwd=os.environ["LOADER_PRIVATE_KEY_PASSPHRASE"],
    )

def load_table(cur, table, files):
    stage_path = f"{STAGE}/{table}/" # the path in the stage where the files will be uploaded
    cur.execute(f"REMOVE {stage_path}") # remove any existing files in the stage for this table
    for f in files:
        cur.execute(f"PUT 'file://{f.as_posix()}' {stage_path} OVERWRITE = TRUE") # upload the file to the stage, overwriting any existing file with the same name
    
    cur.execute("BEGIN") # start a transaction
    cur.execute(f"DELETE FROM RAW.{table}") # delete all rows from the table
    cur.execute(f""" 
        COPY INTO RAW.{table} (record, source_file, source_row_number, _loaded_at)
        FROM (
           SELECT $1, METADATA$FILENAME, METADATA$FILE_ROW_NUMBER, CURRENT_TIMESTAMP()
            FROM {stage_path}
        )
        FILE_FORMAT = (FORMAT_NAME = 'RAW.NDJSON_FORMAT')
        FORCE = TRUE
        ON_ERROR = 'ABORT_STATEMENT'
    """)
    cur.execute("COMMIT") # commit the transaction, making the changes permanent

    cur.execute(f"SELECT COUNT(*) FROM RAW.{table}")
    print(f"RAW.{table}: {cur.fetchone()[0]} rows from {len(files)} file(s)") 

def main():
    tables = sorted(p for p in LANDING_DIR.iterdir() if p.is_dir()) # get a list of all subdirectories in the landing directory, which correspond to tables
    if not tables:
        raise FileNotFoundError("data/landing is empty. Run to_ndjson.py first.")
    conn = connect() # connect to Snowflake
    try:
        cur = conn.cursor()
        for folder in tables:
            load_table(cur, folder.name, sorted(folder.glob("*.ndjson"))) # load each table by calling load_table with the folder name and a list of ndjson files in that folder
    except Exception as e:
        conn.rollback() # rollback the transaction if there is an error
        raise
    finally:
        conn.close() # close the connection to Snowflake

if __name__ == "__main__":
    main()
