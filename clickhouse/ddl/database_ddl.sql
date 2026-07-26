CREATE OR REPLACE TABLE fact_reviews
(
    review_id     UInt32,
    product_id    UInt32,
    user_id       UInt32,
    star          Int8,
    description   String,
    is_public     Bool,
    like_count    Int32,
    dislike_count Int32,
    attachments   Array(String),
    has_photo     Bool,
    has_video     Bool,
    created_at    Datetime,
    updated_at    Datetime,
    version UInt64,
    sign          Int8
) ENGINE = VersionedCollapsingMergeTree(sign, version)
      ORDER BY (product_id, review_id);

CREATE OR REPLACE TABLE dim_users
(
    user_id      UInt64,
    user_name    Nullable(String),
    user_hash_id String,
    user_photo   Nullable(String),
    version UInt64
) ENGINE = ReplacingMergeTree(version)
      ORDER BY (user_id);

CREATE OR REPLACE TABLE fact_products
(
    product_id       UInt32,
    vendor_id        UInt32,
    category_id      UInt32,
    product_name     String,
    price            UInt64,
    primary_price    UInt64,
    stock            Int32,
    status_id        Int8, -- probably enough?
    status_title     String,
    search_score     Float32,
    sales_count_week Int32,
    rating_count     Int32,
    rating_signals   Int32,
    preparation_days Int16,
    weight_grams     Int32,
    is_available     Bool,
    is_saleable      Bool,
    is_free_shipping Bool,
    has_delivery     Bool,
    has_variation    Bool,
    published        Bool,
    sign             Int8,
    version UInt64
) ENGINE = VersionedCollapsingMergeTree(sign, version)
      ORDER BY (product_id, category_id, vendor_id);

CREATE OR REPLACE TABLE dim_vendors
(
    vendor_id                         UInt32,
    vendor_name                       String,
    vendor_identifier                 String,
    vendor_owner_id                   UInt32,
    vendor_owner_city                 String,
    vendor_city_id                    UInt32,
    vendor_province_id                UInt32,
    vendor_status_id                  UInt32,
    vendor_status_title               String,
    vendor_score                      Float32,
    vendor_has_delivery               UInt8,
    free_shipping_to_iran_threshold   UInt64,
    free_shipping_same_city_threshold UInt64,
    updated_at                        Datetime
) ENGINE = ReplacingMergeTree(updated_at)
      ORDER BY (vendor_id);

CREATE OR REPLACE TABLE dim_categories
(
    category_id    UInt32,
    category_title String,
    navigation_id  UInt32,
    updated_at     Datetime
) ENGINE = ReplacingMergeTree(updated_at)
      ORDER BY (category_id);


CREATE OR REPLACE DICTIONARY dict_products
(
    product_id  UInt32,
    category_id UInt32,
    vendor_id   UInt32
)
    PRIMARY KEY product_id
    SOURCE ( CLICKHOUSE(QUERY 'SELECT product_id,
                              any(category_id),
                              any(vendor_id)
                              FROM fact_products
                              GROUP BY product_id
                              HAVING sum(sign) > 0') )
    LAYOUT ( HASHED() )
    LIFETIME ( MIN 300 MAX 600);