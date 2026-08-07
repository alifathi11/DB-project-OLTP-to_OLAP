CREATE TABLE reviews (
    review_id BIGINT PRIMARY KEY,
    product_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    star SMALLINT NOT NULL CHECK (star BETWEEN 1 AND 5),
    description TEXT,
    is_public BOOLEAN NOT NULL,
    like_count INTEGER NOT NULL,
    dislike_count INTEGER NOT NULL,
    is_liked_by_current_user BOOLEAN NOT NULL,
    attachments TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

CREATE TABLE users (
    user_id BIGINT PRIMARY KEY,
    user_name TEXT,
    user_hash_id TEXT NOT NULL,
    user_photo TEXT
);

CREATE TABLE products (
    product_id BIGINT PRIMARY KEY,
    vendor_id BIGINT,
    category_id BIGINT,
    product_name TEXT,
    price BIGINT,
    primary_price BIGINT,
    stock INTEGER,
    status_id INTEGER,
    status_title TEXT,
    search_score DOUBLE PRECISION NOT NULL,
    sales_count_week INTEGER NOT NULL,
    rating_average DOUBLE PRECISION,
    rating_count INTEGER,
    rating_signals INTEGER,
    preparation_days INTEGER,
    weight_grams INTEGER,
    is_available BOOLEAN,
    is_saleable BOOLEAN,
    is_free_shipping BOOLEAN,
    has_delivery BOOLEAN,
    has_variation BOOLEAN,
    published BOOLEAN
);

CREATE TABLE vendors (
    vendor_id BIGINT PRIMARY KEY,
    vendor_name TEXT,
    vendor_identifier TEXT,
    vendor_owner_id BIGINT,
    vendor_owner_city TEXT,
    vendor_city_id INTEGER,
    vendor_province_id INTEGER,
    vendor_status_id INTEGER,
    vendor_status_title TEXT,
    vendor_score DOUBLE PRECISION,
    vendor_has_delivery BOOLEAN,
    free_shipping_to_iran_threshold BIGINT,
    free_shipping_same_city_threshold BIGINT
);

CREATE TABLE categories (
    category_id BIGINT PRIMARY KEY,
    category_title TEXT,
    navigation_id BIGINT
);

CREATE TABLE audit_log (
    audit_id BIGSERIAL PRIMARY KEY,
    table_name TEXT NOT NULL,
    operation TEXT NOT NULL,
    old_data JSONB,
    new_data JSONB NOT NULL,
    changed_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION log_changes()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO audit_log (
        table_name,
        operation,
        old_data,
        new_data
    )
    VALUES (
        TG_TABLE_NAME,
        TG_OP,
        CASE
            WHEN TG_OP = 'UPDATE' THEN TO_JSONB(OLD)
            ELSE NULL
        END,
        TO_JSONB(NEW)
    );

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER reviews_audit_trigger
AFTER INSERT OR UPDATE ON reviews
FOR EACH ROW
EXECUTE FUNCTION log_changes();

CREATE TRIGGER users_audit_trigger
AFTER INSERT OR UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION log_changes();

CREATE TRIGGER products_audit_trigger
AFTER INSERT OR UPDATE ON products
FOR EACH ROW
EXECUTE FUNCTION log_changes();

CREATE TRIGGER vendors_audit_trigger
AFTER INSERT OR UPDATE ON vendors
FOR EACH ROW
EXECUTE FUNCTION log_changes();

CREATE TRIGGER categories_audit_trigger
AFTER INSERT OR UPDATE ON categories
FOR EACH ROW
EXECUTE FUNCTION log_changes();
