SELECT count(*) products, count(distinct product_id) unique_ids,
 count(*)-count(rating) missing_ratings,count(*)-count(rating_count) missing_counts,
 sum(mismatch) discount_discrepancies, min(price) lowest,max(price) highest FROM amazon_products;
