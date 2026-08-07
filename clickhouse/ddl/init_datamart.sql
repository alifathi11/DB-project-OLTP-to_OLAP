-- for query 1
CREATE TABLE dm_vendor_daily_reviews (
    vendor_id UInt64,
    vendor_name String,
    reviews_count Int64,
    ratings_sum Float64,
    date Date
)   ENGINE = SummingMergeTree()
    ORDER BY (date, vendor_id);

CREATE TABLE dm_vendor_weekly_sales (
    vendor_id UInt64,
    vendor_name String,
    total_weekly_sales Int64
)   ENGINE = SummingMergeTree()
    ORDER BY (vendor_id);

-- query 2
CREATE TABLE shipping_stats (
    preparation_days UInt32,
    is_free_shipping Bool,
    review_count Int64,
    ratings_sum Float64
)   ENGINE = SummingMergeTree()
    ORDER BY (preparation_days, is_free_shipping);

-- for query 3
CREATE TABLE dm_category_daily_reviews (
    category_id UInt64,
    category_title String,
    reviews_count Int64,
    ratings_sum Float64,
    date Date
)   ENGINE = SummingMergeTree()
    ORDER BY (date, category_id);

CREATE TABLE dm_category_weekly_sales (
    category_id UInt64,
    category_title String,
    total_weekly_sales Int64
)   ENGINE = SummingMergeTree()
    ORDER BY (category_id);

-- query 4 handled via a materialized view
CREATE TABLE dm_reviews_attachments
(
    has_photo     Bool,
    has_video     Bool,
    reviews_count Int64,
    ratings_sum   Float64,
    like_count    Int64,
    dislike_count Int64
) ENGINE = SummingMergeTree()
      ORDER BY (has_photo, has_video);



CREATE MATERIALIZED VIEW mv_reviews_to_attachments TO dm_reviews_attachments AS
SELECT if(length(JSONExtractArrayRaw(attachments, 'photos')) > 0, 1, 0) AS has_photo,
       JSONHas(attachments, 'videos') AS has_video,
       sum(sign)                 AS reviews_count,
       sum(sign * star)          AS ratings_sum,
       sum(sign * like_count)    AS like_count,
       sum(sign * dislike_count) AS dislike_count
FROM fact_reviews
GROUP BY has_photo, has_video;