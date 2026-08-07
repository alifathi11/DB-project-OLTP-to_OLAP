SET log_queries = 1;
-- Query 1: Top Vendors (Last 7 days)
WITH bounds AS (
    SELECT max(date) AS max_date FROM dm_vendor_daily_reviews
),
vendor_reviews AS (
    SELECT 
        vendor_id,
        vendor_name,
        SUM(reviews_count) AS total_reviews,
        SUM(ratings_sum)   AS total_ratings
    FROM dm_vendor_daily_reviews
    WHERE date >= (SELECT max_date FROM bounds) - 7   -- Last 7 days
    GROUP BY vendor_id, vendor_name
),
vendor_sales AS (
    SELECT 
        vendor_id,
        vendor_name,
        SUM(total_weekly_sales) AS weekly_sales
    FROM dm_vendor_weekly_sales
    GROUP BY vendor_id, vendor_name
)
SELECT 
    COALESCE(r.vendor_id, s.vendor_id) AS vendor_id,
    COALESCE(r.vendor_name, s.vendor_name) AS vendor_name,
    COALESCE(s.weekly_sales, 0) AS total_weekly_sales,
    COALESCE(r.total_reviews, 0) AS reviews_count,
    CASE 
        WHEN r.total_reviews > 0 
        THEN r.total_ratings / r.total_reviews 
        ELSE 0 
    END AS avg_rating
FROM vendor_sales s
FULL OUTER JOIN vendor_reviews r ON s.vendor_id = r.vendor_id
ORDER BY total_weekly_sales DESC;



SELECT
    preparation_days,
    is_free_shipping,
    if(SUM(review_count) > 0, SUM(ratings_sum) / SUM(review_count), 0) AS avg_rating
FROM shipping_stats
GROUP BY preparation_days, is_free_shipping
ORDER BY preparation_days, is_free_shipping;


WITH bounds AS (
    SELECT max(date) AS max_date FROM dm_vendor_daily_reviews
),
category_reviews AS (
    SELECT 
        category_id,
        category_title,
        SUM(reviews_count) AS total_reviews,
        SUM(ratings_sum)   AS total_ratings
    FROM dm_category_daily_reviews
    WHERE date >= (SELECT max_date FROM bounds) - 30    -- Last 30 days
    GROUP BY category_id, category_title
),
category_sales AS (
    SELECT 
        category_id,
        category_title,
        SUM(total_weekly_sales) AS weekly_sales
    FROM dm_category_weekly_sales
    GROUP BY category_id, category_title
)
SELECT 
    COALESCE(r.category_id, s.category_id) AS category_id,
    COALESCE(r.category_title, s.category_title) AS category_title,
    COALESCE(s.weekly_sales, 0) AS total_weekly_sales,
    COALESCE(r.total_reviews, 0) AS reviews_count,
    if(r.total_reviews > 0, r.total_ratings / r.total_reviews, 0) AS avg_rating
FROM category_sales s
FULL OUTER JOIN category_reviews r ON s.category_id = r.category_id
ORDER BY total_weekly_sales DESC
LIMIT 20;


WITH total_summary AS (
    SELECT
        SUM(reviews_count) AS total_reviews,
        SUM(like_count)    AS total_likes
    FROM dm_reviews_attachments
),
grouped AS (
    SELECT
        has_photo,
        has_video,
        SUM(reviews_count) AS reviews_count,
        SUM(like_count)    AS like_count
    FROM dm_reviews_attachments
    GROUP BY has_photo, has_video
)
SELECT
    g.has_photo,
    g.has_video,
    g.reviews_count,
    g.like_count,
    (g.reviews_count * 100.0) / t.total_reviews AS percentage_of_reviews,
    if(g.reviews_count > 0, g.like_count / g.reviews_count, 0) AS avg_likes_per_review
FROM grouped g
CROSS JOIN total_summary t
WHERE g.reviews_count > 0
ORDER BY g.has_photo DESC, g.has_video DESC;