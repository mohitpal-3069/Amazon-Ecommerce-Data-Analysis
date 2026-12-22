-- MySQL 8.0+ | Run from the repository root in the mysql CLI.
SET NAMES utf8mb4;
CREATE DATABASE amazon_analysis CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
USE amazon_analysis;
SOURCE schema.sql
LOAD DATA LOCAL INFILE 'data/catalog.csv' INTO TABLE amazon_products_raw
CHARACTER SET utf8mb4 FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 LINES
;
SOURCE clean_data.sql
SOURCE verify_cleaning.sql
SOURCE queries.sql
