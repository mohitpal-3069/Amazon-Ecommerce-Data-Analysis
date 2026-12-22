from pathlib import Path
import duckdb
import pandas as pd

ROOT=Path(__file__).resolve().parent
def read(name):
    return (ROOT/"offline"/name).read_text(encoding="utf8")

def database():
    db=duckdb.connect()
    db.execute(read("schema.sql"))
    db.execute("INSERT INTO amazon_products_raw SELECT * FROM read_csv(?,all_varchar=true)",[str(ROOT/"data/catalog.csv")])
    db.execute(read("clean_data.sql"))
    return db

def queries():
    return dict(part.split("\n",1) for part in read("queries.sql").split("-- ") if part.strip())

if __name__=="__main__":
    with database() as db:
        print(db.execute(read("verify_cleaning.sql")).fetchall())
        for name,q in queries().items():
            result=db.execute(q).fetchall()
            if name[:2] in ["01","04","06"]: print(name,result[:3])
        d=db.execute("SELECT * FROM amazon_products ORDER BY product_id").df()
        print(d.discount_pct.median(),d.price.median(),d.rating.mean(),d.rating.corr(d.discount_pct),d.main_category.nunique())
        d.to_csv(ROOT/"powerbi/Products.csv",index=False)
