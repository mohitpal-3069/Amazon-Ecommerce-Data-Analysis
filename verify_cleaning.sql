-- Day 1 checks. Every query should be reviewed after clean_data.sql runs.

-- 1. How many source records were retained after removing duplicate product IDs?
SELECT
    (SELECT COUNT(*) FROM amazon_products_raw) AS raw_rows,
    (SELECT COUNT(*) FROM amazon_products) AS clean_rows,
    (SELECT COUNT(*) FROM amazon_products_raw) - (SELECT COUNT(*) FROM amazon_products) AS rows_not_retained;

-- 2. Confirm that no duplicate keys remain.
SELECT product_id, COUNT(*) AS occurrences
FROM amazon_products
GROUP BY product_id
HAVING COUNT(*) > 1;

-- 3. Confirm every constrained numeric column falls in an expected range.
SELECT
    COUNT(*) FILTER (WHERE discounted_price < 0) AS negative_discounted_prices,
    COUNT(*) FILTER (WHERE actual_price < 0) AS negative_actual_prices,
    COUNT(*) FILTER (WHERE discount_percentage NOT BETWEEN 0 AND 100) AS invalid_discounts,
    COUNT(*) FILTER (WHERE rating NOT BETWEEN 0 AND 5) AS invalid_ratings,
    COUNT(*) FILTER (WHERE rating_count < 0) AS negative_rating_counts
FROM amazon_products;

-- 4. Profile data completeness. This tells you what to mention as limitations later.
SELECT
    COUNT(*) AS total_products,
    COUNT(*) FILTER (WHERE rating IS NULL) AS missing_rating,
    COUNT(*) FILTER (WHERE rating_count IS NULL) AS missing_rating_count,
    COUNT(*) FILTER (WHERE discounted_price IS NULL) AS missing_discounted_price,
    COUNT(*) FILTER (WHERE actual_price IS NULL) AS missing_actual_price,
    COUNT(*) FILTER (WHERE main_category IS NULL) AS missing_main_category
FROM amazon_products;

-- 5. Inspect a sample of the final, typed records.
SELECT product_id, product_name, main_category, discounted_price, actual_price,
       discount_percentage, rating, rating_count
FROM amazon_products
ORDER BY rating_count DESC NULLS LAST
LIMIT 10;
SELECT product_id, COUNT(*) AS occurrences
FROM amazon_products
GROUP BY product_id
HAVING COUNT(*) > 1;SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT product_id) AS unique_products,
    MIN(discounted_price) AS min_discounted_price,
    MAX(discounted_price) AS max_discounted_price,
    MIN(actual_price) AS min_actual_price,
    MAX(actual_price) AS max_actual_price,
    MIN(rating) AS min_rating,
    MAX(rating) AS max_rating
FROM amazon_products;