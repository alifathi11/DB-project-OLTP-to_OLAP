WITH vendor_sales AS (SELECT vendor_id,
                             sum(weekly_sales) AS total_weekly_sales
                      FROM dm_vendor_weekly_sales
                      GROUP BY vendor_id)
, vendor_reviews AS (SELECT vendor_id,
                               sum(reviews_count) AS reviews_count,
                               sum(ratings_sum)   AS ratings_sum
                        FROM dm_vendor_daily_reviews
                        WHERE review_date IN ('2024-01-01', '2024-01-08')
                        GROUP BY vendor_id)
SELECT dim_vendors.vendor_id, vendor_name, total_weekly_sales, reviews_count, nullIf(ratings_sum/reviews_count, 0)
FROM dim_vendors
         LEFT JOIN vendor_sales ON dim_vendors.vendor_id = vendor_sales.vendor_id
         LEFT JOIN vendor_reviews ON dim_vendors.vendor_id = vendor_reviews.vendor_id



