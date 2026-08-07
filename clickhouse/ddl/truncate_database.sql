-- Disable the Materialized View temporarily (to avoid errors during truncation)
DROP VIEW IF EXISTS mv_reviews_to_attachments;

-- Truncate Fact tables (this removes all transactional data)
TRUNCATE TABLE fact_reviews;
TRUNCATE TABLE fact_products;
TRUNCATE TABLE dim_users;
TRUNCATE TABLE dim_vendors;
TRUNCATE TABLE dim_categories;

-- Truncate Data Mart tables (they depend on facts)
TRUNCATE TABLE dm_vendor_daily_reviews;
TRUNCATE TABLE dm_vendor_weekly_sales;
TRUNCATE TABLE shipping_stats;
TRUNCATE TABLE dm_category_daily_reviews;
TRUNCATE TABLE dm_category_weekly_sales;
TRUNCATE TABLE dm_reviews_attachments;

-- Recreate the Materialized View
CREATE MATERIALIZED VIEW mv_reviews_to_attachments TO dm_reviews_attachments AS
SELECT if(length(JSONExtractArrayRaw(attachments, 'photos')) > 0, 1, 0) AS has_photo,
       JSONHas(attachments, 'videos') AS has_video,
       sum(sign)                 AS reviews_count,
       sum(sign * star)          AS ratings_sum,
       sum(sign * like_count)    AS like_count,
       sum(sign * dislike_count) AS dislike_count
FROM fact_reviews
GROUP BY has_photo, has_video;

-- Reset the Dictionary cache (so it picks up fresh data)
SYSTEM RELOAD DICTIONARY dict_products;