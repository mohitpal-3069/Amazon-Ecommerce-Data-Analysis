-- 01 Category benchmarks
SELECT main_category,count(*) products,percentile_cont(0.5) within group(order by price) median_inr,avg(discount_pct) avg_discount,avg(rating) avg_rating FROM amazon_products GROUP BY main_category ORDER BY products DESC;
-- 02 Category share
SELECT main_category,100.0*count(*)/sum(count(*)) over() share_pct FROM amazon_products GROUP BY main_category ORDER BY share_pct DESC;
-- 03 Price distribution
SELECT price_band,count(*) products,avg(rating) mean_rating FROM amazon_products GROUP BY price_band ORDER BY price_band;
-- 04 Discount and rating correlation
SELECT main_category,count(rating) observations,corr(rating,discount_pct) correlation FROM amazon_products GROUP BY main_category HAVING count(rating)>=30;
-- 05 Most rated in category
WITH r AS (SELECT *,row_number() over(partition by main_category order by rating_count desc nulls last,product_id) pos FROM amazon_products WHERE rating_count IS NOT NULL) SELECT main_category,product_name,rating_count,pos FROM r WHERE pos<=3 ORDER BY main_category,pos;
-- 06 Discount checks over one percentage point
SELECT product_id,price,list_price,discount_pct,100.0*saving/list_price calculated FROM amazon_products WHERE mismatch=1;
-- 07 Highly rated with limited evidence
SELECT product_name,rating,rating_count FROM amazon_products WHERE rating>=4.5 AND rating_count<100 ORDER BY rating DESC;
-- 08 Largest rupee savings
SELECT product_name,saving,price FROM amazon_products ORDER BY saving DESC LIMIT 20;
-- 09 Price outliers by category
WITH q AS (SELECT main_category,percentile_cont(0.25) within group(order by price) lo,percentile_cont(0.75) within group(order by price) hi FROM amazon_products GROUP BY main_category HAVING count(*)>=20) SELECT main_category,product_id,price,hi+1.5*(hi-lo) upper_fence FROM amazon_products JOIN q USING(main_category) WHERE price>hi+1.5*(hi-lo) ORDER BY price DESC;
-- 10 Discounts by band
SELECT discount_band,count(*) products,avg(rating) mean_rating,avg(saving) mean_saving FROM amazon_products GROUP BY discount_band ORDER BY discount_band;
-- 11 Products below category mean with above average ratings
WITH b AS (SELECT *,avg(price) over(partition by main_category) p,avg(rating) over(partition by main_category) r FROM amazon_products) SELECT product_name,price,p,rating,r FROM b WHERE price<p AND rating>r AND rating_count>=1000;
-- 12 Subcategory depth
SELECT main_category,sub_category,count(*) products,count(distinct price) price_points FROM amazon_products GROUP BY main_category,sub_category ORDER BY products DESC;
-- 13 Rating concentration by product decile
WITH d AS (SELECT rating_count,ntile(10) over(order by rating_count desc,product_id) bucket FROM amazon_products WHERE rating_count IS NOT NULL) SELECT bucket,sum(rating_count) ratings FROM d GROUP BY bucket ORDER BY bucket;
-- 14 Weighted versus simple rating
SELECT main_category,avg(rating) simple_mean,sum(rating*rating_count)/nullif(sum(rating_count),0) weighted_mean FROM amazon_products WHERE rating IS NOT NULL AND rating_count IS NOT NULL GROUP BY main_category;
-- 15 Discount scenario at 15 percent off list
SELECT main_category,avg(price) current_mean,avg(list_price*0.85) scenario_mean FROM amazon_products GROUP BY main_category;
-- 16 Repeated identifiers in source
SELECT product_id,count(*) source_rows,count(distinct category) category_paths FROM amazon_products_raw GROUP BY product_id HAVING count(*)>1 ORDER BY source_rows DESC;
