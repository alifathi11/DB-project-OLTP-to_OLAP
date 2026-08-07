CREATE DATABASE IF NOT EXISTS sales_dw;
USE sales_dw;

CREATE OR REPLACE TABLE fact_reviews
(
    review_id     UInt32,
    product_id    UInt32,
    user_id       UInt32,
    star          Int8,
    description   Nullable(String),
    is_public     Bool,
    like_count    Int32,
    dislike_count Int32,
    attachments   String,
    has_photo     Bool,
    has_video     Bool,
    created_at    Datetime,
    updated_at    Datetime,
    version       UInt64,
    sign          Int8
) ENGINE = VersionedCollapsingMergeTree(sign, version)
      ORDER BY (product_id, review_id);

CREATE OR REPLACE TABLE dim_users
(
    user_id      UInt64,
    user_name    Nullable(String),
    user_hash_id String,
    user_photo   Nullable(String),
    version      UInt64
) ENGINE = ReplacingMergeTree(version)
      ORDER BY (user_id);

CREATE OR REPLACE TABLE fact_products
(
    product_id       UInt32,
    vendor_id        Nullable(UInt32),
    category_id      Nullable(UInt32),
    product_name     Nullable(String),
    price            Nullable(UInt32),
    primary_price    Nullable(UInt32),
    stock            Nullable(UInt32),
    status_id        Nullable(UInt32),
    status_title     Nullable(String),
    search_score     Float32,
    sales_count_week UInt32,
    rating_count     Nullable(UInt32),
    rating_signals   Nullable(UInt32),
    preparation_days Nullable(UInt16),
    weight_grams     Nullable(UInt32),
    is_available     Nullable(Bool),
    is_saleable      Nullable(Bool),
    is_free_shipping Nullable(Bool),
    has_delivery     Nullable(Bool),
    has_variation    Nullable(Bool),
    published        Nullable(Bool),
    sign             Int8,
    version          UInt64
) ENGINE = VersionedCollapsingMergeTree(sign, version)
      ORDER BY (product_id);

CREATE OR REPLACE TABLE dim_vendors
(
    vendor_id                         UInt32,
    vendor_name                       Nullable(String),
    vendor_identifier                 Nullable(String),
    vendor_owner_id                   Nullable(UInt64),
    vendor_owner_city                 Nullable(String),
    vendor_city_id                    Nullable(UInt32),
    vendor_province_id                Nullable(UInt32),
    vendor_status_id                  Nullable(UInt32),
    vendor_status_title               Nullable(String),
    vendor_score                      Nullable(Float64),
    vendor_has_delivery               Nullable(Bool),
    free_shipping_to_iran_threshold   Nullable(UInt64),
    free_shipping_same_city_threshold Nullable(UInt64),
    version                           UInt64
) ENGINE = ReplacingMergeTree(version)
      ORDER BY (vendor_id);


CREATE OR REPLACE TABLE dim_categories
(
    category_id    UInt32,
    category_title String,
    navigation_id  Nullable(UInt32),
    version        UInt64
) ENGINE = ReplacingMergeTree(version)
      ORDER BY (category_id);

CREATE OR REPLACE DICTIONARY dict_products
(
    product_id  UInt32,
    category_id Nullable(UInt32),
    vendor_id   Nullable(UInt32)
)
    PRIMARY KEY product_id
    SOURCE ( CLICKHOUSE(QUERY 'SELECT product_id,
                              argMax(category_id, version) AS category_id,
                              argMax(vendor_id, version) AS vendor_id
                              FROM sales_dw.fact_products
                              GROUP BY product_id') )
    LAYOUT ( HASHED() )
    LIFETIME ( MIN 300 MAX 600);


-- for query 1
CREATE TABLE dm_vendor_daily_reviews (
    vendor_id UInt64,
    vendor_name String,
    reviews_count Int64,
    ratings_sum Float64,
    date Date
)   ENGINE = SummingMergeTree()
    ORDER BY (date, vendor_id);

CREATE TABLE dm_vendor_weekly_sales (
    vendor_id UInt64,
    vendor_name String,
    total_weekly_sales Int64
)   ENGINE = SummingMergeTree()
    ORDER BY (vendor_id);

-- query 2
CREATE TABLE shipping_stats (
    preparation_days UInt32,
    is_free_shipping Bool,
    review_count Int64,
    ratings_sum Float64
)   ENGINE = SummingMergeTree()
    ORDER BY (preparation_days, is_free_shipping);

-- for query 3
CREATE TABLE dm_category_daily_reviews (
    category_id UInt64,
    category_title String,
    reviews_count Int64,
    ratings_sum Float64,
    date Date
)   ENGINE = SummingMergeTree()
    ORDER BY (date, category_id);

CREATE TABLE dm_category_weekly_sales (
    category_id UInt64,
    category_title String,
    total_weekly_sales Int64
)   ENGINE = SummingMergeTree()
    ORDER BY (category_id);

-- query 4 handled via a materialized view
CREATE TABLE dm_reviews_attachments
(
    has_photo     Bool,
    has_video     Bool,
    reviews_count Int64,
    ratings_sum   Float64,
    like_count    Int64,
    dislike_count Int64
) ENGINE = SummingMergeTree()
      ORDER BY (has_photo, has_video);



CREATE MATERIALIZED VIEW mv_reviews_to_attachments TO dm_reviews_attachments AS
SELECT if(length(JSONExtractArrayRaw(attachments, 'photos')) > 0, 1, 0) AS has_photo,
       JSONHas(attachments, 'videos') AS has_video,
       sum(sign)                 AS reviews_count,
       sum(sign * star)          AS ratings_sum,
       sum(sign * like_count)    AS like_count,
       sum(sign * dislike_count) AS dislike_count
FROM fact_reviews
GROUP BY has_photo, has_video;