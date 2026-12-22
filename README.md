# Market Lens · Amazon India

## MySQL 8 analytics

From the repository root connect to a trusted local MySQL 8 server with `mysql --local-infile=1 --default-character-set=utf8mb4 -u YOUR_USER -p`. Run `SOURCE run_mysql.sql` at the mysql prompt. The server must allow local imports (check `SHOW VARIABLES LIKE 'local_infile';`). The script creates **amazon_analysis**. Use a fresh schema name for a second import. It does not drop existing data. Stop on any import errors.

The MySQL scripts import the eight raw catalog fields, clean prices and ratings, deduplicate products and run 16 analyses. The Streamlit app uses the bundled offline DuckDB queries in offline/.

Which discounts merit review, and how reliable are product ratings? This analysis compares price, discount and customer feedback across 1,351 unique products. The median offer is ₹899 with a 49% median advertised discount.

![Category overview](screenshots/overview.png)

[Power BI project](powerbi/Amazon.pbip) · [Business findings](insights.md) · [SQL queries](queries.sql) · [Ratings](screenshots/ratings.png) · [Scenario](screenshots/scenario.png)

## Run locally

Extract the project and open Start Dashboard.cmd on Windows with Python 3.12. Alternatively, use a virtual environment in the project folder.

```sh
python -m pip install -r requirements.txt
python pipeline.py
python -m unittest -v
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

|View|Use|
|---|---|
|Overview|Filter category and price range, compare medians and rating averages.|
|Price lab|Set a discount against list prices and export hypothetical offers.|
|Ratings|Review rating concentration, correlation and small samples.|
|Product explorer|Find a product name or ID and download the selection.|
|Price monitor|Compare authorized observations with the historical snapshot.|
|SQL & quality|Inspect the whole dataset using 16 saved queries and validation checks.|

## Monitoring

The historical dataset cannot supply today's Amazon offers. Price monitor accepts a manual CSV upload or reads a regularly replaced local file specified by AMAZON_PRICE_CSV. It checks the file every minute while open. An uploaded file stays unchanged until replaced. Provide one row per product ID, positive prices in INR and UTC observation times. Compare exactly matching IDs only. Unknown IDs are counted separately. Observations at least 24 hours old trigger a warning. The 10% drop threshold is a review flag relative to the historical snapshot.

```csv
product_id,price,observed_at
```

Set the variable in PowerShell before starting the app, for example `$env:AMAZON_PRICE_CSV="C:\Exports\prices.csv"`. Use an authorized export outside the repository. The app has no authentication. Do not attach private data to a public deployment.

[Frankfurter](https://api.frankfurter.dev/v1/latest?base=USD&symbols=INR) supplies a dated USD/INR reference. The app rechecks hourly or on demand. Conversion illustrates currency exposure only. Price collection from Amazon and intraday exchange quotes are outside this project.

## Data and reproduction

The first eight product fields of [Karkavel's Kaggle Amazon Sales Dataset](https://www.kaggle.com/datasets/karkavelrajaj/amazon-sales-dataset) are stored in data/catalog.csv. User names, review text and user IDs are excluded. No order date, units sold, costs or revenue are provided. This is a product sample, so no sales forecasts are inferred.

```mermaid
flowchart LR
 A[Kaggle snapshot] --> B[SQL parsing and deduplication]
 B --> C[DuckDB or MySQL]
 C --> D[Power BI snapshot]
 C --> E[Streamlit]
 F[Authorized CSV] --> E
 G[Daily FX] --> E
```



Use [the Power BI guide](powerbi/README.md) to refresh the embedded report. The container definition and GitHub workflow are provided for deployment and testing. No hosted app or scheduled external service is required.

## Price alerts and hosting

Use Price monitor to compare consecutive snapshots. Keep the same browser session open and update the local file or replace the upload. Each ID needs a newer timestamp to establish a change. Repeated checks retain the latest comparison. Records absent from the next snapshot lose their history. Reset comparison clears the selected source's baseline. The adjustable threshold defaults to 10%. Alerts exclude observations at least 24 hours old. Archive differences are shown separately. No live Amazon retailer connection is bundled.

The Render blueprint runs the Docker dashboard on port 8501. For a public example leave AMAZON_PRICE_CSV unset. Power BI stays a separate local report. Microsoft’s Tabular Object Model loaded the model definition with 14 columns and 17 measures. Desktop refresh and visual rendering require Power BI Desktop.

## Authorized HTTPS pricing

Private installations can set AMAZON_PRICE_URL to a trusted direct HTTPS CSV endpoint with product_id, price (INR), observed_at (UTC). An optional AMAZON_PRICE_TOKEN is sent as a bearer token. Keep credentials out of Git. Uploads take precedence over AMAZON_PRICE_CSV, which takes precedence over HTTPS. Only direct HTTP 200 responses up to 5 MB are accepted. The open monitor polls once per minute per session. Disable polling if the provider limits requests. Every visitor can view the configured data, so leave both feed settings unset on public hosts.

No provider or subscription is included. This connector consumes CSV exports, not the Amazon Creators API JSON format. Check the provider permits your intended use before connecting.
