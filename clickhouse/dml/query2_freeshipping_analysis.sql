CREATE TABLE shipping_stats (
    preparation_days UInt32,
    is_free_shipping Bool,
    review_count Int64,
    ratings_sum Float64
)   ENGINE = SummingMergeTree()
    ORDER BY (preparation_days, is_free_shipping);

INSERT INTO shipping_stats (preparation_days, is_free_shipping, review_count, ratings_sum)
SELECT p.preparation_days,
           p.is_free_shipping,
           sum(r.sign),
           sum(r.sign * r.star)
FROM fact_products p LEFT JOIN fact_reviews r ON p.product_id = r.product_id
GROUP BY p.preparation_days, p.is_free_shipping