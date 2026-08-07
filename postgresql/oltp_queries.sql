\set ON_ERROR_STOP on
\timing on

SET statement_timeout = 0;

\echo ===== Q1: Top vendors =====
EXPLAIN (ANALYZE, BUFFERS)
WITH bounds AS (
    SELECT MAX(created_at) AS max_date FROM reviews
),
product_stats AS (
    SELECT
        vendor_id,
        SUM(sales_count_week)::BIGINT AS total_weekly_sales
    FROM products
    WHERE vendor_id IS NOT NULL
    GROUP BY vendor_id
),
review_stats AS (
    SELECT
        p.vendor_id,
        COUNT(*)::BIGINT AS review_count_last_week
    FROM reviews r
    JOIN products p ON p.product_id = r.product_id
    CROSS JOIN bounds b
    WHERE p.vendor_id IS NOT NULL
      AND r.created_at >= b.max_date - INTERVAL '7 days'
    GROUP BY p.vendor_id
)
SELECT
    v.vendor_id,
    v.vendor_name,
    ps.total_weekly_sales,
    v.vendor_score AS average_vendor_rating,
    COALESCE(rs.review_count_last_week, 0) AS review_count_last_week
FROM product_stats ps
JOIN vendors v ON v.vendor_id = ps.vendor_id
LEFT JOIN review_stats rs ON rs.vendor_id = ps.vendor_id
ORDER BY ps.total_weekly_sales DESC, v.vendor_score DESC NULLS LAST
LIMIT 20;

\echo ===== Q2: Free shipping and rating =====
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    p.preparation_days,
    p.is_free_shipping,
    AVG(r.star) AS average_product_rating
FROM products p
JOIN reviews r ON p.product_id = r.product_id
WHERE p.preparation_days IS NOT NULL
  AND p.is_free_shipping IS NOT NULL
GROUP BY p.preparation_days, p.is_free_shipping
ORDER BY p.preparation_days, p.is_free_shipping;

\echo ===== Q3: Trending categories =====
EXPLAIN (ANALYZE, BUFFERS)
WITH bounds AS (
    SELECT MAX(created_at) AS max_date FROM reviews
),
product_stats AS (
    SELECT
        category_id,
        SUM(sales_count_week)::BIGINT AS total_weekly_sales
    FROM products
    WHERE category_id IS NOT NULL
    GROUP BY category_id
),
review_stats AS (
    SELECT
        p.category_id,
        COUNT(*)::BIGINT AS review_count_last_month,
        avg(r.star) AS review_avg
    FROM reviews r
    JOIN products p ON p.product_id = r.product_id
    CROSS JOIN bounds b
    WHERE p.category_id IS NOT NULL
      AND r.created_at >= b.max_date - INTERVAL '1 month'
    GROUP BY p.category_id
)
SELECT
    c.category_id,
    c.category_title,
    COALESCE(ps.total_weekly_sales, 0) AS total_weekly_sales,
    COALESCE(rs.review_count_last_month, 0) AS review_count_last_month,
    COALESCE(review_avg, 0) AS reviews_avg_last_month
FROM categories c
LEFT JOIN product_stats ps ON ps.category_id = c.category_id
LEFT JOIN review_stats rs ON rs.category_id = c.category_id
ORDER BY total_weekly_sales DESC, review_count_last_month DESC
LIMIT 20;

\echo ===== Q4: Review media effect =====
EXPLAIN (ANALYZE, BUFFERS)
WITH classified AS (
    SELECT
        CASE
            WHEN jsonb_array_length(
                COALESCE(attachments::jsonb -> 'photos', '[]'::jsonb)
            ) > 0
            OR NULLIF(attachments::jsonb ->> 'video', '') IS NOT NULL
            THEN TRUE
            ELSE FALSE
        END AS has_media,
        like_count
    FROM reviews
),
summary AS (
    SELECT
        has_media,
        COUNT(*)::BIGINT AS review_count,
        AVG(like_count) AS average_like_count,
        SUM(like_count)::BIGINT AS total_likes
    FROM classified
    GROUP BY has_media
)
SELECT
    has_media,
    review_count,
    ROUND(100.0 * review_count / SUM(review_count) OVER (), 2) AS review_percent,
    average_like_count,
    total_likes
FROM summary
ORDER BY has_media DESC;
