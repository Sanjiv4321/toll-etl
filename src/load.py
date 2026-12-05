from getpass import getpass
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

FIXES = {
    "Andhra pradesh": "Andhra Pradesh", "MadhyaPradesh": "Madhya Pradesh",
    "Amravati": "Maharashtra", "Chandrapur": "Maharashtra", "Nagpur": "Maharashtra",
    "Nashik": "Maharashtra", "Pandharpur": "Maharashtra",
    "Baghpat": "Uttar Pradesh", "Raebareli": "Uttar Pradesh", "Varanasi": "Uttar Pradesh",
    "Banglore": "Karnataka", "Bathinda": "Punjab", "Bhiwani": "Haryana",
    "Dindigul": "Tamil Nadu", "Hyderabad": "Telangana", "Mancherial": "Telangana",
    "Rajkot": "Gujarat", "Sambalpur": "Odisha", "Vijayawada": "Andhra Pradesh",
}

df = pd.read_csv("data/toll_clean.csv")
df["state_raw"] = df["state"]
df["state"] = df["state"].str.strip().replace(FIXES)

changed = df[df["state"] != df["state_raw"]]
print(changed[["plaza", "state_raw", "state"]].drop_duplicates().to_string(index=False))
print("States:", df["state"].nunique())
print("Duplicates:", df.duplicated(["plaza", "state", "month"]).sum())

url = URL.create("mysql+pymysql", username="root", password=getpass("MySQL password: "),
                 host="127.0.0.1", port=3306, database="toll")
df.to_sql("stg_toll", create_engine(url), index=False, if_exists="replace", chunksize=2000)
print("Loaded", len(df), "rows")

df.to_parquet("data/toll_curated.parquet", index=False)
print("Saved curated Parquet")