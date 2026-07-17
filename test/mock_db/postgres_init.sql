CREATE TABLE reviews (
    id BIGSERIAL PRIMARY KEY,
    product_id BIGINT NOT NULL,
    star SMALLINT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE audit (
    id BIGSERIAL PRIMARY KEY,
    table_name TEXT NOT NULL,
    operation TEXT NOT NULL,
    new_data JSONB NOT NULL
);

CREATE OR REPLACE FUNCTION log_review_changes()
RETURNS TRIGGER AS $$ 
BEGIN 
    INSERT INTO audit (
        table_name,
        operation,
        new_data
    )
    VALUES (
        TG_TABLE_NAME,
        TG_OP,
        TO_JSONB(NEW)
    );

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER reviews_audit_trigger
AFTER INSERT OR UPDATE ON reviews 
FOR EACH ROW 
EXECUTE FUNCTION log_review_changes();

INSERT INTO reviews (
    product_id,
    star,
    description
)
VALUES 
    (101, 5, 'محصول عالی بود'),
    (102, 3, 'ارسال کمی دیر انجام شد');