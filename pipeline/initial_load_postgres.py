from io import StringIO
import json
from pathlib import Path

import pandas as pd
from psycopg import sql

from config import CHECKPOINT_FILE
from postgres_db import get_postgres_connection


CHUNK_SIZE = 50_000

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PRODUCTS_CSV = PROJECT_ROOT / "data" / "BaSalam.products.csv"
REVIEWS_CSV = PROJECT_ROOT / "data" / "BaSalam.reviews.csv"


REVIEWS_SOURCE_COLUMNS = [
    "productId",
    "star",
    "user_id",
    "isPublic",
    "id",
    "createdAt",
    "updatedAt",
    "isLikedByCurrentUser",
    "likeCount",
    "dislikeCount",
    "attachments",
    "user_id_of_user",
    "name_of_user",
    "hash_id_of_user",
    "photo_of_user",
    "description",
]


PRODUCTS_SOURCE_COLUMNS = [
    "_id",
    "_score",
    "sales_count_week",
    "name",
    "price",
    "status_id",
    "status_title",
    "stock",
    "rating_count",
    "rating_signals",
    "primaryPrice",
    "preparationDays",
    "weight",
    "categoryId",
    "has_delivery",
    "has_variation",
    "navigation_id",
    "vendor_name",
    "vendor_identifier",
    "vendor_freeShippingToIran",
    "vendor_freeShippingToSameCity",
    "vendor_cityId",
    "vendor_provinceId",
    "vendor_has_delivery",
    "vendor_score",
    "vendor_id",
    "vendor_status_id",
    "vendor_status_title",
    "vendor_owner_city",
    "vendor_owner_id",
    "isFreeShipping",
    "IsAvailable",
    "IsSaleable",
    "categoryTitle",
    "published",
]


def to_nullable_integer(series):
    numeric = pd.to_numeric(series, errors="coerce")

    fractional_values = numeric.dropna() % 1 != 0

    if fractional_values.any():
        raise ValueError(
            f"Non-integer value found in column: {series.name}"
        )

    return numeric.astype("Int64")


def normalize_boolean(value):
    if pd.isna(value):
        return pd.NA

    if isinstance(value, bool):
        return value

    normalized = str(value).strip().lower()

    if normalized == "true":
        return True

    if normalized == "false":
        return False

    raise ValueError(f"Invalid boolean value: {value}")


def to_nullable_boolean(series):
    return series.map(normalize_boolean).astype("boolean")


def copy_dataframe(cursor, table_name, dataframe):
    if dataframe.empty:
        return

    columns = list(dataframe.columns)

    buffer = StringIO()

    dataframe.to_csv(
        buffer,
        index=False,
        header=False,
        na_rep=r"\N",
    )

    buffer.seek(0)

    copy_query = sql.SQL(
        """
        COPY {} ({})
        FROM STDIN
        WITH (
            FORMAT CSV,
            NULL '\\N'
        )
        """
    ).format(
        sql.Identifier(table_name),
        sql.SQL(", ").join(
            sql.Identifier(column)
            for column in columns
        ),
    )

    with cursor.copy(copy_query) as copy:
        copy.write(buffer.getvalue())


def prepare_reviews(chunk):
    result = pd.DataFrame(
        {
            "review_id": chunk["id"],
            "product_id": chunk["productId"],
            "user_id": chunk["user_id"],
            "star": chunk["star"],
            "description": chunk["description"],
            "is_public": chunk["isPublic"],
            "like_count": chunk["likeCount"],
            "dislike_count": chunk["dislikeCount"],
            "is_liked_by_current_user": (
                chunk["isLikedByCurrentUser"]
            ),
            "attachments": chunk["attachments"].str.replace("'", '"').str.replace("None", "null"),
            "created_at": chunk["createdAt"],
            "updated_at": chunk["updatedAt"],
        }
    )

    integer_columns = [
        "review_id",
        "product_id",
        "user_id",
        "star",
        "like_count",
        "dislike_count",
    ]

    for column in integer_columns:
        result[column] = to_nullable_integer(result[column])

    result["is_public"] = to_nullable_boolean(
        result["is_public"]
    )

    result["is_liked_by_current_user"] = (
        to_nullable_boolean(
            result["is_liked_by_current_user"]
        )
    )

    result["created_at"] = pd.to_datetime(
        result["created_at"],
        errors="raise",
    )

    result["updated_at"] = pd.to_datetime(
        result["updated_at"],
        errors="raise",
    )

    return result


def prepare_users(chunk):
    result = pd.DataFrame(
        {
            "user_id": chunk["user_id_of_user"],
            "user_name": chunk["name_of_user"],
            "user_hash_id": chunk["hash_id_of_user"],
            "user_photo": chunk["photo_of_user"],
        }
    )

    result["user_id"] = to_nullable_integer(
        result["user_id"]
    )

    return result


def prepare_products(chunk):
    result = pd.DataFrame(
        {
            "product_id": chunk["_id"],
            "vendor_id": chunk["vendor_id"],
            "category_id": chunk["categoryId"],
            "product_name": chunk["name"],
            "price": chunk["price"],
            "primary_price": chunk["primaryPrice"],
            "stock": chunk["stock"],
            "status_id": chunk["status_id"],
            "status_title": chunk["status_title"],
            "search_score": chunk["_score"],
            "sales_count_week": chunk["sales_count_week"],
            "rating_count": chunk["rating_count"],
            "rating_signals": chunk["rating_signals"],
            "preparation_days": chunk["preparationDays"],
            "weight_grams": chunk["weight"],
            "is_available": chunk["IsAvailable"],
            "is_saleable": chunk["IsSaleable"],
            "is_free_shipping": chunk["isFreeShipping"],
            "has_delivery": chunk["has_delivery"],
            "has_variation": chunk["has_variation"],
            "published": chunk["published"],
        }
    )

    integer_columns = [
        "product_id",
        "vendor_id",
        "category_id",
        "price",
        "primary_price",
        "stock",
        "status_id",
        "sales_count_week",
        "rating_count",
        "rating_signals",
        "preparation_days",
        "weight_grams",
    ]

    for column in integer_columns:
        result[column] = to_nullable_integer(result[column])

    boolean_columns = [
        "is_available",
        "is_saleable",
        "is_free_shipping",
        "has_delivery",
        "has_variation",
        "published",
    ]

    for column in boolean_columns:
        result[column] = to_nullable_boolean(result[column])

    result["search_score"] = pd.to_numeric(
        result["search_score"],
        errors="raise",
    )

    return result


def prepare_vendors(chunk):
    result = pd.DataFrame(
        {
            "vendor_id": chunk["vendor_id"],
            "vendor_name": chunk["vendor_name"],
            "vendor_identifier": chunk["vendor_identifier"],
            "vendor_owner_id": chunk["vendor_owner_id"],
            "vendor_owner_city": chunk["vendor_owner_city"],
            "vendor_city_id": chunk["vendor_cityId"],
            "vendor_province_id": chunk["vendor_provinceId"],
            "vendor_status_id": chunk["vendor_status_id"],
            "vendor_status_title": chunk["vendor_status_title"],
            "vendor_score": chunk["vendor_score"],
            "vendor_has_delivery": chunk["vendor_has_delivery"],
            "free_shipping_to_iran_threshold": (
                chunk["vendor_freeShippingToIran"]
            ),
            "free_shipping_same_city_threshold": (
                chunk["vendor_freeShippingToSameCity"]
            ),
        }
    )

    integer_columns = [
        "vendor_id",
        "vendor_owner_id",
        "vendor_city_id",
        "vendor_province_id",
        "vendor_status_id",
        "free_shipping_to_iran_threshold",
        "free_shipping_same_city_threshold",
    ]

    for column in integer_columns:
        result[column] = to_nullable_integer(result[column])

    result["vendor_score"] = pd.to_numeric(
        result["vendor_score"],
        errors="coerce",
    )

    result["vendor_has_delivery"] = to_nullable_boolean(
        result["vendor_has_delivery"]
    )

    return result


def prepare_categories(chunk):
    result = pd.DataFrame(
        {
            "category_id": chunk["categoryId"],
            "category_title": chunk["categoryTitle"],
            "navigation_id": chunk["navigation_id"],
        }
    )

    result["category_id"] = to_nullable_integer(
        result["category_id"]
    )

    result["navigation_id"] = to_nullable_integer(
        result["navigation_id"]
    )

    return result


def create_staging_tables(cursor):
    cursor.execute(
        """
        CREATE TEMP TABLE staging_reviews
        (
            LIKE reviews INCLUDING DEFAULTS
        );

        CREATE TEMP TABLE staging_users (
            user_id BIGINT,
            user_name TEXT,
            user_hash_id TEXT,
            user_photo TEXT
        );

        CREATE TEMP TABLE staging_vendors (
            vendor_id BIGINT,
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

        CREATE TEMP TABLE staging_categories (
            category_id BIGINT,
            category_title TEXT,
            navigation_id BIGINT
        );
        """
    )


def finalize_dimension_tables(cursor):
    cursor.execute(
        """
        INSERT INTO users (
            user_id,
            user_name,
            user_hash_id,
            user_photo
        )
        SELECT DISTINCT ON (user_id)
            user_id,
            user_name,
            user_hash_id,
            user_photo
        FROM staging_users
        WHERE
            user_id IS NOT NULL
            AND user_hash_id IS NOT NULL
        ORDER BY
            user_id,
            (user_photo IS NOT NULL) DESC,
            (user_name IS NOT NULL) DESC;
        """
    )

    cursor.execute(
        """
        INSERT INTO vendors (
            vendor_id,
            vendor_name,
            vendor_identifier,
            vendor_owner_id,
            vendor_owner_city,
            vendor_city_id,
            vendor_province_id,
            vendor_status_id,
            vendor_status_title,
            vendor_score,
            vendor_has_delivery,
            free_shipping_to_iran_threshold,
            free_shipping_same_city_threshold
        )
        SELECT DISTINCT ON (vendor_id)
            vendor_id,
            vendor_name,
            vendor_identifier,
            vendor_owner_id,
            vendor_owner_city,
            vendor_city_id,
            vendor_province_id,
            vendor_status_id,
            vendor_status_title,
            vendor_score,
            vendor_has_delivery,
            free_shipping_to_iran_threshold,
            free_shipping_same_city_threshold
        FROM staging_vendors
        WHERE vendor_id IS NOT NULL
        ORDER BY
            vendor_id,
            (vendor_name IS NOT NULL) DESC,
            (vendor_score IS NOT NULL) DESC;
        """
    )

    cursor.execute(
        """
        INSERT INTO categories (
            category_id,
            category_title,
            navigation_id
        )
        SELECT DISTINCT ON (category_id)
            category_id,
            category_title,
            navigation_id
        FROM staging_categories
        WHERE category_id IS NOT NULL
        ORDER BY
            category_id,
            (category_title IS NOT NULL) DESC,
            (navigation_id IS NOT NULL) DESC;
        """
    )


def load_reviews(connection):
    processed_total = 0
    inserted_total = 0

    chunks = pd.read_csv(
        REVIEWS_CSV,
        usecols=REVIEWS_SOURCE_COLUMNS,
        chunksize=CHUNK_SIZE,
        low_memory=False,
    )

    for chunk_number, chunk in enumerate(chunks, start=1):
        reviews = prepare_reviews(chunk)
        users = prepare_users(chunk)

        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE staging_reviews")

            copy_dataframe(
                cursor,
                "staging_reviews",
                reviews,
            )

            copy_dataframe(
                cursor,
                "staging_users",
                users,
            )

            cursor.execute(
                """
                INSERT INTO reviews (
                    review_id,
                    product_id,
                    user_id,
                    star,
                    description,
                    is_public,
                    like_count,
                    dislike_count,
                    is_liked_by_current_user,
                    attachments,
                    created_at,
                    updated_at
                )
                SELECT
                    review_id,
                    product_id,
                    user_id,
                    star,
                    description,
                    is_public,
                    like_count,
                    dislike_count,
                    is_liked_by_current_user,
                    attachments,
                    created_at,
                    updated_at
                FROM staging_reviews
                ON CONFLICT (review_id) DO NOTHING
                """
            )

            inserted_count = cursor.rowcount

        connection.commit()

        processed_total += len(reviews)
        inserted_total += inserted_count

        print(
            f"reviews chunk {chunk_number}: "
            f"{processed_total:,} processed, "
            f"{inserted_total:,} inserted"
        )


def load_products(connection):
    total = 0

    chunks = pd.read_csv(
        PRODUCTS_CSV,
        usecols=PRODUCTS_SOURCE_COLUMNS,
        chunksize=CHUNK_SIZE,
        low_memory=False,
    )

    for chunk_number, chunk in enumerate(chunks, start=1):
        products = prepare_products(chunk)
        vendors = prepare_vendors(chunk)
        categories = prepare_categories(chunk)

        with connection.cursor() as cursor:
            copy_dataframe(cursor, "products", products)
            copy_dataframe(cursor, "staging_vendors", vendors)
            copy_dataframe(
                cursor,
                "staging_categories",
                categories,
            )

        connection.commit()

        total += len(products)

        print(
            f"products chunk {chunk_number}: "
            f"{total:,} rows loaded"
        )


def reset_checkpoint():
    checkpoint_path = Path(CHECKPOINT_FILE)

    checkpoint_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    checkpoint_path.write_text(
        "0",
        encoding="utf-8",
    )


def show_final_counts(cursor):
    tables = [
        "reviews",
        "users",
        "products",
        "vendors",
        "categories",
        "audit_log",
    ]

    print("\nFinal row counts:")

    for table in tables:
        cursor.execute(
            sql.SQL("SELECT COUNT(*) AS count FROM {}").format(
                sql.Identifier(table)
            )
        )

        count = cursor.fetchone()["count"]

        print(f"{table}: {count:,}")


def run():
    if not PRODUCTS_CSV.exists():
        raise FileNotFoundError(PRODUCTS_CSV)

    if not REVIEWS_CSV.exists():
        raise FileNotFoundError(REVIEWS_CSV)

    connection = get_postgres_connection()

    try:
        with connection.cursor() as cursor:
            # Triggerهای audit فقط در همین session غیرفعال می‌شوند.
            cursor.execute(
                "SET session_replication_role = replica"
            )

            cursor.execute(
                """
                TRUNCATE TABLE
                    audit_log,
                    reviews,
                    users,
                    products,
                    vendors,
                    categories
                RESTART IDENTITY
                """
            )

            create_staging_tables(cursor)

        connection.commit()

        print("Loading reviews and users...")
        load_reviews(connection)

        print("\nLoading products, vendors and categories...")
        load_products(connection)

        print("\nCreating dimension tables...")

        with connection.cursor() as cursor:
            finalize_dimension_tables(cursor)

        connection.commit()

        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE audit_log RESTART IDENTITY")
            cursor.execute("ANALYZE")
            show_final_counts(cursor)

        connection.commit()

        reset_checkpoint()

        print("\nInitial PostgreSQL load completed.")

    except Exception:
        connection.rollback()
        raise

    finally:
        try:
            connection.rollback()

            with connection.cursor() as cursor:
                cursor.execute(
                    "SET session_replication_role = origin"
                )

            connection.commit()

        finally:
            connection.close()


if __name__ == "__main__":
    run()
