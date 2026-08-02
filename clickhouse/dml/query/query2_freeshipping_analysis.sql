-- Query 2: Free Shipping Optimization
SELECT 
    preparation_days,
    is_free_shipping,
    SUM(review_count) AS total_reviews,
    SUM(ratings_sum) AS total_ratings,
    CASE 
        WHEN SUM(review_count) > 0 
        THEN SUM(ratings_sum) / SUM(review_count) 
        ELSE 0 
    END AS avg_rating
FROM shipping_stats
GROUP BY preparation_days, is_free_shipping
ORDER BY preparation_days, is_free_shipping;