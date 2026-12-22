CREATE TABLE amazon_products AS
WITH parsed AS (
 SELECT trim(product_id) product_id, trim(product_name) product_name,
 substring_index(category,'|',1) main_category, substring_index(substring_index(category,'|',2),'|',-1) sub_category,
 cast(replace(replace(discounted_price,'₹',''),',','') as decimal(12,2)) price,
 cast(replace(replace(actual_price,'₹',''),',','') as decimal(12,2)) list_price,
 cast(replace(discount_percentage,'%','') as signed) discount_pct,
 cast(nullif(rating,'|') as decimal(3,1)) rating,
 cast(nullif(replace(rating_count,',',''),'') as signed) rating_count
 FROM amazon_products_raw
), ranked AS (
 SELECT *,row_number() over(partition by product_id order by rating_count desc,
 rating desc, main_category,sub_category,product_name,price,list_price,discount_pct) rn
 FROM parsed WHERE product_id<>'' AND price>0 AND list_price>=price
 AND discount_pct between 0 and 100 AND (rating is null or rating between 1 and 5)
)
SELECT product_id, product_name,main_category,sub_category,price,list_price,
 discount_pct,rating,rating_count,list_price-price saving,
 case when price<500 then 'A · Under 500' when price<2000 then 'B · 500–1999'
 when price<10000 then 'C · 2000–9999' else 'D · 10000+' end price_band,
 case when discount_pct<20 then 'A · 0–19%' when discount_pct<40 then 'B · 20–39%'
 when discount_pct<60 then 'C · 40–59%' else 'D · 60%+' end discount_band,
 case when rating_count is null then 'Unknown' when rating_count<100 then 'Low'
 when rating_count<1000 then 'Medium' else 'High' end evidence,
 case when abs(100.0*(list_price-price)/list_price-discount_pct)>1 then 1 else 0 end mismatch
FROM ranked WHERE rn=1;

ALTER TABLE amazon_products ADD PRIMARY KEY(product_id), ADD INDEX category_price(main_category(80),price);
CREATE VIEW category_benchmarks AS
WITH ordered AS (
 SELECT main_category,price,rating,discount_pct,
 ROW_NUMBER() OVER(PARTITION BY main_category ORDER BY price,product_id) i,
 COUNT(*) OVER(PARTITION BY main_category) n FROM amazon_products
)
SELECT main_category,count(*) products,avg(discount_pct) avg_discount,avg(rating) avg_rating,
 MAX(IF(i=FLOOR(1+(n-1)*0.25),price,NULL))*(1-MOD((COUNT(*)-1)*0.25,1))+MAX(IF(i=CEIL(1+(n-1)*0.25),price,NULL))*MOD((COUNT(*)-1)*0.25,1) lo,
 MAX(IF(i=FLOOR(1+(n-1)*0.50),price,NULL))*(1-MOD((COUNT(*)-1)*0.50,1))+MAX(IF(i=CEIL(1+(n-1)*0.50),price,NULL))*MOD((COUNT(*)-1)*0.50,1) median_inr,
 MAX(IF(i=FLOOR(1+(n-1)*0.75),price,NULL))*(1-MOD((COUNT(*)-1)*0.75,1))+MAX(IF(i=CEIL(1+(n-1)*0.75),price,NULL))*MOD((COUNT(*)-1)*0.75,1) hi
FROM ordered GROUP BY main_category;
