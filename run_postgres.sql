\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA amazon_analysis;
SET LOCAL search_path TO amazon_analysis;
\i schema.sql
\copy amazon_products_raw FROM 'data/catalog.csv' CSV HEADER
\i clean_data.sql
\i verify_cleaning.sql
\i queries.sql
COMMIT;
