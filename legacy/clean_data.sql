-- Day 1: transform raw CSV text into validated analytics-ready values.
-- The raw table is never modified; rerun this script safely after a reload.

TRUNCATE TABLE amazon_products;

WITH standardized AS (
    SELECT
        NULLIF(BTRIM(product_id), '') AS product_id,
        NULLIF(BTRIM(product_name), '') AS product_name,
        NULLIF(BTRIM(category), '') AS category,
        NULLIF(BTRIM(about_product), '') AS about_product,
        NULLIF(BTRIM(user_id), '') AS user_id,
        NULLIF(BTRIM(user_name), '') AS user_name,
        NULLIF(BTRIM(review_id), '') AS review_id,
        NULLIF(BTRIM(review_title), '') AS review_title,
        NULLIF(BTRIM(review_content), '') AS review_content,
        NULLIF(BTRIM(img_link), '') AS img_link,
        NULLIF(BTRIM(product_link), '') AS product_link,
        NULLIF(REGEXP_REPLACE(discounted_price, '[^0-9.]', '', 'g'), '')::NUMERIC(10,2) AS discounted_price,
        NULLIF(REGEXP_REPLACE(actual_price, '[^0-9.]', '', 'g'), '')::NUMERIC(10,2) AS actual_price,
        NULLIF(REGEXP_REPLACE(discount_percentage, '[^0-9.]', '', 'g'), '')::NUMERIC(5,2) AS discount_percentage,
        NULLIF(REGEXP_REPLACE(rating, '[^0-9.]', '', 'g'), '')::NUMERIC(2,1) AS rating,
        NULLIF(REGEXP_REPLACE(rating_count, '[^0-9]', '', 'g'), '')::INTEGER AS rating_count
    FROM amazon_products_raw
),
valid_rows AS (
    SELECT *
    FROM standardized
    WHERE product_id IS NOT NULL
      AND product_name IS NOT NULL
      AND (discounted_price IS NULL OR discounted_price >= 0)
      AND (actual_price IS NULL OR actual_price >= 0)
      AND (discount_percentage IS NULL OR discount_percentage BETWEEN 0 AND 100)
      AND (rating IS NULL OR rating BETWEEN 0 AND 5)
      AND (rating_count IS NULL OR rating_count >= 0)
),
deduplicated AS (
    SELECT DISTINCT ON (product_id) *
    FROM valid_rows
    ORDER BY product_id, rating_count DESC NULLS LAST, rating DESC NULLS LAST
)
INSERT INTO amazon_products (
    product_id, product_name, category, main_category, sub_category,
    discounted_price, actual_price, discount_percentage, rating, rating_count,
    about_product, user_id, user_name, review_id, review_title, review_content,
    img_link, product_link
)
SELECT
    product_id,
    product_name,
    category,
    SPLIT_PART(category, '|', 1) AS main_category,
    NULLIF(SPLIT_PART(category, '|', 2), '') AS sub_category,
    discounted_price,
    actual_price,
    discount_percentage,
    rating,
    rating_count,
    about_product, user_id, user_name, review_id, review_title, review_content,
    img_link, product_link
FROM deduplicated;

