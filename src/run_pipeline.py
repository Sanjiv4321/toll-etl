import logging
import subprocess
import sys
from getpass import getpass
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import URL

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler("pipeline.log")])

for script in ["src/extract.py", "src/load.py"]:
    logging.info("Running %s", script)
    subprocess.run([sys.executable, script], check=True)

url = URL.create("mysql+pymysql", username="root",
                 password=getpass("MySQL password (for schema and checks): "),
                 host="127.0.0.1", port=3306, database="toll")
conn = create_engine(url).raw_connection()
cur = conn.cursor()

logging.info("Building star schema")
for statement in Path("sql/01_star_schema.sql").read_text(encoding="utf-8-sig").split(";"):
    if statement.strip():
        cur.execute(statement)
conn.commit()

CHECKS = {
    "row counts match": "SELECT (SELECT COUNT(*) FROM stg_toll) = (SELECT COUNT(*) FROM fact_toll)",
    "txn totals match": "SELECT (SELECT SUM(txn_count) FROM stg_toll) = (SELECT SUM(txn_count) FROM fact_toll)",
    "no negative values": "SELECT COUNT(*) = 0 FROM fact_toll WHERE txn_count < 0 OR amount < 0",
}
failed = []
for name, query in CHECKS.items():
    cur.execute(query)
    passed = cur.fetchone()[0] == 1
    logging.info("%s: %s", name, "PASS" if passed else "FAIL")
    if not passed:
        failed.append(name)

cur.execute("""
    CREATE TABLE IF NOT EXISTS pipeline_runs (
        run_id INT AUTO_INCREMENT PRIMARY KEY,
        run_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        fact_rows INT,
        status VARCHAR(10))
""")
cur.execute("INSERT INTO pipeline_runs (fact_rows, status) "
            "SELECT COUNT(*), %s FROM fact_toll",
            ("failed" if failed else "success",))
conn.commit()        
conn.close()

if failed:
    sys.exit(f"Checks failed: {failed}")
logging.info("Pipeline finished")