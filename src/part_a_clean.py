import sqlite3
from pathlib import Path
import pandas as pd

RAW, CLEAN = Path("data/raw"), Path("data/clean")
subs_raw = pd.read_csv(RAW / "subscribers.csv")
rech_raw = pd.read_csv(RAW / "recharges.csv", dtype={"amount_inr": str})
plans = pd.read_csv(RAW / "plans.csv")

for name, df in [("subscribers", subs_raw), ("recharges", rech_raw)]:
    print(f"\n=== {name} ===")
    print("shape:", df.shape, "| duplicate rows:", df.duplicated().sum())
    print(pd.DataFrame({"dtype": df.dtypes.astype(str), "missing": df.isna().sum(),
  "missing_pct": (df.isna().mean() * 100).round(2)}))  
print("city spellings:", subs_raw["city"].nunique())
print("auto_renew spellings:", subs_raw["auto_renew"].nunique())
print("non-numeric amounts:", pd.to_numeric(rech_raw["amount_inr"], errors="coerce").isna().sum())
print("unknown subscribers:", (~rech_raw["subscriber_id"].isin(subs_raw["subscriber_id"])).sum())
print("ages outside 10-100:", (~subs_raw["age"].dropna().between(10, 100)).sum())
subs = subs_raw.drop_duplicates().copy()

CITY_MAP = {"bangalore": "Bengaluru", "bombay": "Mumbai", "madras": "Chennai",
            "calcutta": "Kolkata", "new delhi": "Delhi", "hyd": "Hyderabad"}
key = subs["city"].str.strip().str.lower()
subs["city"] = key.map(lambda c: CITY_MAP.get(c, c.title()))

subs["auto_renew"] = subs["auto_renew"].str.strip().str.lower().map(
    {"y": "Yes", "yes": "Yes", "n": "No", "no": "No"})

bad = subs["age"].notna() & ~subs["age"].between(10, 100)
subs.loc[bad, "age"] = pd.NA
rech = rech_raw.drop_duplicates().copy()
rech = rech[rech["subscriber_id"].isin(subs["subscriber_id"])].copy()
rech["status"] = rech["status"].str.strip().str.lower()

num = pd.to_numeric(rech["amount_inr"], errors="coerce")
monthly = rech["subscriber_id"].map(subs.set_index("subscriber_id")["monthly_recharge_inr"])
rech["amount_inr"] = num.where(num.notna(), monthly).astype(float)
rech["recharge_date"] = pd.to_datetime(rech["recharge_date"])
print(len(rech))                                     # 12985
print(rech["status"].value_counts())                 # success 11442, failed 1422, pending 121
print(rech.loc[rech["status"] == "success", "amount_inr"].sum())   # 6457573.0
CLEAN.mkdir(parents=True, exist_ok=True)
subs.to_csv(CLEAN / "subscribers.csv", index=False)
rech.to_csv(CLEAN / "recharges.csv", index=False, date_format="%Y-%m-%d")
plans.to_csv(CLEAN / "plans.csv", index=False)
db = Path("data/tataplay.db")
if db.exists():
    db.unlink()
rech_db = rech.assign(recharge_date=rech["recharge_date"].dt.strftime("%Y-%m-%d"))
con = sqlite3.connect(db)
subs.to_sql("subscribers", con, index=False)
rech_db.to_sql("recharges", con, index=False)
plans.to_sql("plans", con, index=False)

sql_text = Path("sql/queries.sql").read_text()
for q in [q.strip() for q in sql_text.split(";") if q.strip()]:
    print(pd.read_sql_query(q, con).head(10))
con.close()
