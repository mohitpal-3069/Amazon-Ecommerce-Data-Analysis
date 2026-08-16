# Amazon E-commerce Data Analysis

## Project Overview

An end-to-end data analysis project using PostgreSQL and SQL to clean, validate, and analyze Amazon product data. The project focuses on product pricing, discounts, ratings, reviews, and category-level analysis.

## Dataset

The dataset contains Amazon product-level information including:

- Product ID and product name
- Product category and subcategory
- Actual price
- Discounted price
- Discount percentage
- Product rating
- Rating count
- Review information

The original CSV data is preserved in a raw PostgreSQL table before cleaning and transformation.

## Day 1 — Data Preparation & Cleaning

The project uses a two-table approach:

- `amazon_products_raw` — stores the original imported CSV data.
- `amazon_products` — stores the cleaned and analytics-ready data.

### Data Cleaning

The cleaning process includes:

- Standardizing text fields
- Removing unnecessary whitespace
- Converting price fields from text to numeric values
- Converting ratings to numeric values
- Converting rating counts to integers
- Cleaning discount percentages
- Separating product categories into main and subcategories
- Removing invalid records
- Removing duplicate product IDs

### Data Validation

The cleaned dataset was validated for:

- Duplicate product IDs
- Missing values
- Invalid price values
- Invalid discount percentages
- Invalid ratings
- Invalid rating counts
- Overall numeric ranges

### Current Data Quality Results

| Metric | Result |
|---|---:|
| Raw records | 1,465 |
| Cleaned records | 1,351 |
| Records not retained | 114 |
| Unique product IDs | 1,351 |
| Discounted price range | 39 – 77,990 |
| Actual price range | 39 – 139,990 |
| Rating range | 2.0 – 5.0 |

The cleaned dataset contains no duplicate product IDs and passes the implemented numeric range validation checks.

## Project Structure

```text
Amazon-Ecommerce-Data-Analysis/
│
├── schema.sql
├── clean_data.sql
├── verify_cleaning.sql
├── queries.sql
├── insights.md
└── README.md
```

### SQL Files

- `schema.sql` — creates the raw and cleaned database tables.
- `clean_data.sql` — transforms raw text data into an analytics-ready format.
- `verify_cleaning.sql` — performs data-quality and validation checks.
- `queries.sql` — contains SQL analysis queries.
- `insights.md` — documents business insights derived from the analysis.

## Tools Used

- PostgreSQL
- SQL
- GitHub

## Project Status

**Completed:** Data import, cleaning, transformation, and validation.

**Next:** Exploratory SQL analysis of pricing, discounts, ratings, reviews, and product categories.
