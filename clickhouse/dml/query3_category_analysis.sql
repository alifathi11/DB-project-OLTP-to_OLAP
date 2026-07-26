CREATE TABLE dm_category_daily_reviews (
    category_id UInt64,
    category_title String,
    reviews_count Int64,
    ratings_sum Float64,
    date Date
)   ENGINE = SummingMergeTree()
    ORDER BY (category_id, date);

INSERT INTO dm_category_daily_reviews (category_id,
                                     category_title,
                                     reviews_count,
                                     ratings_sum,
                                     date)
SELECT c.category_id,
       c.category_title,
       sum(r.sign),
       sum(r.sign * r.star),
       toDate(r.created_at)
FROM dim_categories c LEFT JOIN fact_reviews r
    ON c.category_id = dictGet('dict_products', 'category_id', r.product_id)
group by toDate(r.created_at), c.category_id, c.category_title;

CREATE TABLE dm_category_weekly_sales (
    category_id UInt64,
    category_title String,
    total_weekly_sales Int64
)   ENGINE = SummingMergeTree()
    ORDER BY (category_id);

INSERT INTO dm_category_weekly_sales (category_id, category_title, total_weekly_sales)
SELECT c.category_id,
       c.category_title,
       sum(p.sign * p.sales_count_week)
FROM dim_categories c LEFT JOIN fact_products p
ON c.category_id = dictGet('dict_products', 'category_id', p.product_id)
GROUP BY c.category_id, c.category_title;

