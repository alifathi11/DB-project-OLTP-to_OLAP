-- Query 1: Top Vendors (Last 7 days)
WITH vendor_reviews AS (
    SELECT 
        vendor_id,
        vendor_name,
        SUM(reviews_count) AS total_reviews,
        SUM(ratings_sum)   AS total_ratings
    FROM dm_vendor_daily_reviews
    WHERE date >= '2024-01-01'   -- Last 7 days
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
ORDER BY total_weekly_sales DESC
LIMIT 10;