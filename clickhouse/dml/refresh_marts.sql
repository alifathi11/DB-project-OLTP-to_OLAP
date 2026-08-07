SYSTEM RELOAD DICTIONARY dict_products;
------------------------------------------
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

INSERT INTO dm_vendor_weekly_sales (vendor_id, vendor_name, total_weekly_sales)
SELECT v.vendor_id,
       v.vendor_name,
       sum(p.sign * p.sales_count_week)
FROM dim_vendors v LEFT JOIN fact_products p
ON v.vendor_id = dictGet('dict_products', 'vendor_id', p.product_id)
GROUP BY v.vendor_id, v.vendor_name;
------------------------------------------------------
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

INSERT INTO dm_category_weekly_sales (category_id, category_title, total_weekly_sales)
SELECT c.category_id,
       c.category_title,
       sum(p.sign * p.sales_count_week)
FROM dim_categories c LEFT JOIN fact_products p
ON c.category_id = dictGet('dict_products', 'category_id', p.product_id)
GROUP BY c.category_id, c.category_title;


INSERT INTO shipping_stats (preparation_days, is_free_shipping, review_count, ratings_sum)
SELECT p.preparation_days,
           p.is_free_shipping,
           sum(r.sign),
           sum(r.sign * r.star)
FROM fact_products p LEFT JOIN fact_reviews r ON p.product_id = r.product_id
GROUP BY p.preparation_days, p.is_free_shipping