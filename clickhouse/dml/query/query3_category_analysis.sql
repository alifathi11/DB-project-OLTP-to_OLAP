-- Query 3: Trending Categories (Last 30 days reviews + Weekly Sales)
WITH category_reviews AS (
    SELECT 
        category_id,
        category_title,
        SUM(reviews_count) AS total_reviews,
        SUM(ratings_sum)   AS total_ratings
    FROM dm_category_daily_reviews
    WHERE date >= '2024-01-01'    -- Last 30 days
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
    CASE 
        WHEN r.total_reviews > 0 
        THEN r.total_ratings / r.total_reviews 
        ELSE 0 
    END AS avg_rating
FROM category_sales s
FULL OUTER JOIN category_reviews r ON s.category_id = r.category_id
ORDER BY total_weekly_sales DESC
LIMIT 10;