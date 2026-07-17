CREATE DATABASE IF NOT EXISTS sales_dw;

CREATE TABLE IF NOT EXISTS sales_dw.reviews 
(
    id Int64,
    product_id Int64,
    star Int16,
    description String
)
ENGINE = ReplacingMergeTree
ORDER BY id;