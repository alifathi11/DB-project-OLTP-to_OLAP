-- Query 4: Multimedia Impact on User Engagement
WITH total_summary AS (
    SELECT 
        SUM(reviews_count) AS total_reviews,
        SUM(like_count)    AS total_likes
    FROM dm_reviews_attachments
)
SELECT 
    a.has_photo,
    a.has_video,
    a.reviews_count,
    a.like_count,
    -- Percentage of total reviews for this combination
    (a.reviews_count * 100.0) / t.total_reviews AS percentage_of_reviews,
    -- Average likes per review for this combination
    CASE 
        WHEN a.reviews_count > 0 
        THEN a.like_count / a.reviews_count 
        ELSE 0 
    END AS avg_likes_per_review
FROM dm_reviews_attachments a
CROSS JOIN total_summary t
WHERE a.reviews_count > 0
ORDER BY a.has_photo DESC, a.has_video DESC;