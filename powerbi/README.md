# Amazon India Power BI report

Extract the full ZIP to a short folder and open Amazon.pbip in a recent Power BI Desktop with project and enhanced report support. Keep both companion folders together. Use Home > Refresh to read the embedded snapshot. No external credentials are required. Save a separate PBIX copy if needed.

|Page|Analysis|
|---|---|
|Overview|Category mix, price bands and four headline KPIs|
|Price comparison|Median listed and offered prices in INR, plus a fixed 15% discount scenario|
|Discounts|Advertised discount mix and deep offers of at least 60%|
|Rating evidence|Coverage, rating-count tiers and weighted ratings|

Without slicers, expect 1,351 products, median price ₹899, median discount 49% and mean rating 4.09. Each row describes one product. This single-table model avoids duplicate fact counts.

Desktop refresh rereads the embedded snapshot. To change it, run python pipeline.py and python powerbi/build_report.py from the full project root after updating data/catalog.csv. Back up manual edits first. The generator rewrites the project. Live file monitoring and FX are available separately in Streamlit.

The PBIR schemas and field bindings were checked programmatically. Desktop rendering and DAX evaluation remain unverified.
