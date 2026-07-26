CREATE TABLE dm_vendor_daily_reviews (
    vendor_id UInt64,
    vendor_name String,
    reviews_count Int64,
    ratings_sum Float64,
    date Date
)   ENGINE = SummingMergeTree()
    ORDER BY (vendor_id, date);

INSERT INTO dm_vendor_daily_reviews (vendor_id,
                                     vendor_name,
                                     reviews_count,
                                     ratings_sum,
                                     date)
SELECT v.vendor_id,
       v.vendor_name,
       sum(r.sign),
       sum(r.sign * r.star),
       toDate(r.created_at)
FROM dim_vendors v LEFT JOIN fact_reviews r
    ON v.vendor_id = dictGet('dict_products', 'vendor_id', r.product_id)
group by toDate(r.created_at), v.vendor_id, v.vendor_name;

CREATE TABLE dm_vendor_weekly_sales (
    vendor_id UInt64,
    vendor_name String,
    total_weekly_sales Int64
)   ENGINE = SummingMergeTree()
    ORDER BY (vendor_id);

INSERT INTO dm_vendor_weekly_sales (vendor_id, vendor_name, total_weekly_sales)
SELECT v.vendor_id,
       v.vendor_name,
       sum(p.sign * p.sales_count_week)
FROM dim_vendors v LEFT JOIN fact_products p
ON v.vendor_id = dictGet('dict_products', 'vendor_id', p.product_id)
GROUP BY v.vendor_id, v.vendor_name;








WITH vendor_reviews AS (
    SELECT vendor_id, vendor_name, (sum(ratings_sum) OVER (PARTITION BY ))

    FROM dm_vendor_daily_reviews
)

