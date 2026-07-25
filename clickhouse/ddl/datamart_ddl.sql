-- sum of daily reviews for a product
CREATE OR REPLACE TABLE dm_product_daily_reviews
(
    product_id    UInt32,
    review_date   Date,
    reviews_count Int32,
    ratings_sum   Float64
) ENGINE = SummingMergeTree()
      ORDER BY (product_id, review_date);

CREATE MATERIALIZED VIEW mv_dm_product_daily_reviews TO dm_product_daily_reviews AS
SELECT product_id,
       toDate(created_at) AS review_date,
       sum(sign)          AS reviews_count,
       sum(star * sign)   AS ratings_sum
FROM fact_reviews
GROUP BY (product_id, review_date);

-- sum of daily reviews for a vendor. aggregated over an aggregated table
CREATE TABLE dm_vendor_daily_reviews
(
    vendor_id     UInt32,
    review_date     Date,
    reviews_count Int64,
    ratings_sum   Float64
) ENGINE = SummingMergeTree()
      ORDER BY (vendor_id, review_date);

CREATE MATERIALIZED VIEW mv_product_reviews_to_vendor TO dm_vendor_daily_reviews AS
SELECT dictGet('dict_products', 'vendor_id', product_id) AS vendor_id,
       review_date,
       sum(reviews_count)                                AS reviews_count,
       sum(ratings_sum)                                  AS ratings_sum
FROM dm_product_daily_reviews
GROUP BY vendor_id, review_date;

-- sum of weekly sales for a vendor. joined with the previous table to display 'top_vendors'
CREATE TABLE dm_vendor_weekly_sales
(
    vendor_id    UInt32,
    weekly_sales Int64
) ENGINE SummingMergeTree()
      ORDER BY (vendor_id);

CREATE MATERIALIZED VIEW mv_product_sales_to_vendor TO dm_vendor_weekly_sales AS
SELECT vendor_id,
       sum(sign * sales_count_week) AS weekly_sales
FROM fact_products
GROUP BY vendor_id;

-- sum of daily reviews for a category. literally the same logic as the vendors
CREATE TABLE category_daily_reviews
(
    category_id   UInt32,
    review_date     Date,
    reviews_count Int64,
    ratings_sum   Float64
) ENGINE = SummingMergeTree()
      ORDER BY (category_id, review_date);

CREATE MATERIALIZED VIEW mv_product_reviews_to_category TO category_daily_reviews AS
SELECT dictGet('dict_products', 'category_id', product_id) AS category_id,
       review_date,
       sum(reviews_count)                                  AS reviews_count,
       sum(ratings_sum)                                    AS ratings_sum
FROM dm_product_daily_reviews
GROUP BY category_id, review_date;

-- sum of weekly sales by category
CREATE OR REPLACE TABLE dm_category_weekly_sales
(
    category_id  UInt32,
    weekly_sales Int64
) ENGINE SummingMergeTree()
      ORDER BY (category_id);

CREATE MATERIALIZED VIEW mv_product_sales_to_category TO dm_category_weekly_sales AS
SELECT category_id,
       sum(sign * sales_count_week) AS weekly_sales
FROM fact_products
GROUP BY category_id;

-- group reviews by attachment types
CREATE TABLE dm_attachment_reviews
(
    has_photo     Bool,
    has_video     Bool,
    reviews_count Int64,
    ratings_sum   Float64,
    like_count    Int64,
    dislike_count Int64
) ENGINE = SummingMergeTree()
      ORDER BY (has_photo, has_video);

CREATE MATERIALIZED VIEW mv_reviews_to_attachment TO dm_attachment_reviews AS
SELECT has_photo,
       has_video,
       sum(sign)                 AS reviews_count,
       sum(sign * star)          AS ratings_sum,
       sum(sign * like_count)    AS like_count,
       sum(sign * dislike_count) AS dislike_count
FROM fact_reviews
GROUP BY has_photo, has_video;