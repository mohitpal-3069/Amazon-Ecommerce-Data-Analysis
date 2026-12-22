import unittest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch
import pandas as pd
import requests
from streamlit.testing.v1 import AppTest
from pipeline import ROOT, database, queries, read

class TestCatalog(unittest.TestCase):
    def test_validation(self):
        with database() as db:
            self.assertEqual(db.execute(read("verify_cleaning.sql")).fetchone()[:5],(1351,1351,1,2,0))
            self.assertEqual(db.execute("select count(*) from amazon_products_raw").fetchone()[0],1465)
            self.assertEqual(len(queries()),16)
            for name,q in queries().items():
                db.execute(q).fetchall()

    def test_export(self):
        with database() as db:
            clean=db.execute("SELECT * FROM amazon_products ORDER BY product_id").df()
            pd.testing.assert_frame_equal(clean,pd.read_csv(ROOT/"powerbi/Products.csv"),check_dtype=False)

    @patch("requests.get",side_effect=requests.Timeout())
    def test_app(self,_):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"feed.csv"
            asin=pd.read_csv(ROOT/"powerbi/Products.csv").product_id.iloc[0]
            f.write_text(f"product_id,price,observed_at\n{asin},120,2025-01-01T00:00:00Z\n")
            with patch.dict(os.environ,AMAZON_PRICE_CSV=str(f)):
                app=AppTest.from_file("dashboard.py",default_timeout=40).run()
                self.assertFalse(app.exception)
                for page in ["Price lab","Ratings","Product explorer","SQL & quality","Price monitor"]:
                    app.radio[0].set_value(page).run()
                    self.assertFalse(app.exception)
                    self.assertTrue(app.dataframe)
                self.assertEqual(len(app.dataframe[0].value),1)
                f.write_text(f.read_text()+f"{asin},200,2025-01-01T00:00:00Z\n")
                app.run()
                self.assertTrue(app.error)

class MonitorTests(unittest.TestCase):
    def test_observation_history(self):
        from monitoring import compare
        now=pd.Timestamp("2026-01-03",tz="UTC")
        def check(day,price,old):
            return compare(pd.DataFrame(dict(product_id=["A"],price=[price],observed_at=[now-pd.Timedelta(days=day)])),old,now)
        first=check(2,100,None)
        self.assertTrue(first.stale.iloc[0])
        self.assertTrue(first.previous_INR.isna().all())
        second=check(0,75,first)
        self.assertEqual(check(0,75,second).since_previous_pct.iloc[0],-25)
        with self.assertRaises(ValueError):
            check(0,81,second)
        with self.assertRaises(ValueError):
            check(1,81,second)


class FeedTests(unittest.TestCase):
    @patch("requests.get")
    def test_https(self, get):
        from monitoring import fetch_snapshot
        response=get.return_value.__enter__.return_value
        response.status_code=200
        response.iter_content.return_value=[b"product_id,price,observed_at\n",b"B001,99,2026-01-01T00:00:00Z"]
        data=fetch_snapshot("https://example.invalid/prices.csv","test-token")
        self.assertIn(b"B001,99",data)
        self.assertFalse(get.call_args.kwargs["allow_redirects"])
        response.status_code=302
        with self.assertRaises(ValueError):
            fetch_snapshot("https://example.invalid/prices.csv")
        with self.assertRaises(ValueError):
            fetch_snapshot("http://example.invalid/feed")
