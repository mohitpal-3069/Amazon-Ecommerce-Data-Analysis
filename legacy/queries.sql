SELECT product_name, rating
FROM amazon_products
WHERE rating ~ '^[0-9]+(\.[0-9]+)?$'
ORDER BY rating::DECIMAL DESC
LIMIT 10;