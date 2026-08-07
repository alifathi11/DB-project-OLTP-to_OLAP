import random
import signal
import time
import uuid
from datetime import datetime

from postgres_db import get_postgres_connection


INTERVAL_SECONDS = 1
RUN_MARKER = f"generator:{uuid.uuid4().hex}"


def next_id(cursor, table_name, id_column):
    cursor.execute(
        f"SELECT COALESCE(MAX({id_column}), 0) + 1 AS next_id FROM {table_name}"
    )
    return cursor.fetchone()["next_id"]


def insert_review(cursor):
    review_id = next_id(cursor, "reviews", "review_id")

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
        VALUES (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s
        )
        """,
        (
            review_id,
            random.randint(1, 10_000),
            random.randint(1, 10_000),
            random.randint(1, 5),
            f"[{RUN_MARKER}] generated review {review_id}",
            random.choice([True, False]),
            random.randint(0, 100),
            random.randint(0, 10),
            random.choice([True, False]),
            "{'photos': [], 'video': None}",
            datetime.now(),
            datetime.now(),
        ),
    )

    return f"INSERT reviews review_id={review_id}"


def update_review(cursor):
    cursor.execute(
        """
        SELECT review_id
        FROM reviews
        WHERE description LIKE %s
        ORDER BY RANDOM()
        LIMIT 1
        """,
        (f"%{RUN_MARKER}%",),
    )
    row = cursor.fetchone()

    if row is None:
        return insert_review(cursor)

    cursor.execute(
        """
        UPDATE reviews
        SET
            star = %s,
            like_count = like_count + 1,
            updated_at = %s
        WHERE review_id = %s
        """,
        (
            random.randint(1, 5),
            datetime.now(),
            row["review_id"],
        ),
    )

    return f"UPDATE reviews review_id={row['review_id']}"


def insert_user(cursor):
    user_id = next_id(cursor, "users", "user_id")

    cursor.execute(
        """
        INSERT INTO users (
            user_id,
            user_name,
            user_hash_id,
            user_photo
        )
        VALUES (%s, %s, %s, %s)
        """,
        (
            user_id,
            f"user_{user_id}",
            f"{RUN_MARKER}:{user_id}",
            None,
        ),
    )

    return f"INSERT users user_id={user_id}"


def update_user(cursor):
    cursor.execute(
        """
        SELECT user_id
        FROM users
        WHERE user_hash_id LIKE %s
        ORDER BY RANDOM()
        LIMIT 1
        """,
        (f"%{RUN_MARKER}%",),
    )
    row = cursor.fetchone()

    if row is None:
        return insert_user(cursor)

    cursor.execute(
        """
        UPDATE users
        SET user_name = %s
        WHERE user_id = %s
        """,
        (
            f"updated_user_{row['user_id']}_{int(time.time())}",
            row["user_id"],
        ),
    )

    return f"UPDATE users user_id={row['user_id']}"


def insert_product(cursor):
    product_id = next_id(cursor, "products", "product_id")

    cursor.execute(
        """
        INSERT INTO products (
            product_id,
            vendor_id,
            category_id,
            product_name,
            price,
            primary_price,
            stock,
            status_id,
            status_title,
            search_score,
            sales_count_week,
            rating_count,
            rating_signals,
            preparation_days,
            weight_grams,
            is_available,
            is_saleable,
            is_free_shipping,
            has_delivery,
            has_variation,
            published
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s
        )
        """,
        (
            product_id,
            random.randint(1, 1000),
            random.randint(1, 100),
            f"[{RUN_MARKER}] product_{product_id}",
            random.randint(10_000, 10_000_000),
            random.randint(10_000, 10_000_000),
            random.randint(0, 1000),
            2976,
            "در دسترس",
            random.random() * 500,
            random.randint(0, 100),
            random.randint(0, 5000),
            random.randint(0, 5000),
            random.randint(0, 30),
            random.randint(1, 100_000),
            random.choice([True, False]),
            random.choice([True, False]),
            random.choice([True, False]),
            random.choice([True, False]),
            random.choice([True, False]),
            random.choice([True, False]),
        ),
    )

    return f"INSERT products product_id={product_id}"


def update_product(cursor):
    cursor.execute(
        """
        SELECT product_id
        FROM products
        WHERE product_name LIKE %s
        ORDER BY RANDOM()
        LIMIT 1
        """,
        (f"%{RUN_MARKER}%",),
    )
    row = cursor.fetchone()

    if row is None:
        return insert_product(cursor)

    cursor.execute(
        """
        UPDATE products
        SET
            stock = %s,
            price = %s,
            search_score = %s
        WHERE product_id = %s
        """,
        (
            random.randint(0, 1000),
            random.randint(10_000, 10_000_000),
            random.random() * 500,
            row["product_id"],
        ),
    )

    return f"UPDATE products product_id={row['product_id']}"


def insert_vendor(cursor):
    vendor_id = next_id(cursor, "vendors", "vendor_id")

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
        VALUES (
            %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s
        )
        """,
        (
            vendor_id,
            f"vendor_{vendor_id}",
            f"{RUN_MARKER}:{vendor_id}",
            random.randint(1, 100_000),
            "تهران",
            random.randint(1, 3000),
            random.randint(1, 35),
            2987,
            "فعال",
            random.random(),
            random.choice([True, False]),
            random.randint(0, 10_000_000),
            random.randint(0, 10_000_000),
        ),
    )

    return f"INSERT vendors vendor_id={vendor_id}"


def update_vendor(cursor):
    cursor.execute(
        """
        SELECT vendor_id
        FROM vendors
        WHERE vendor_identifier LIKE %s
        ORDER BY RANDOM()
        LIMIT 1
        """,
        (f"%{RUN_MARKER}%",),
    )
    row = cursor.fetchone()

    if row is None:
        return insert_vendor(cursor)

    cursor.execute(
        """
        UPDATE vendors
        SET
            vendor_score = %s,
            vendor_has_delivery = %s
        WHERE vendor_id = %s
        """,
        (
            random.random(),
            random.choice([True, False]),
            row["vendor_id"],
        ),
    )

    return f"UPDATE vendors vendor_id={row['vendor_id']}"


def insert_category(cursor):
    category_id = next_id(cursor, "categories", "category_id")

    cursor.execute(
        """
        INSERT INTO categories (
            category_id,
            category_title,
            navigation_id
        )
        VALUES (%s, %s, %s)
        """,
        (
            category_id,
            f"[{RUN_MARKER}] category_{category_id}",
            random.randint(1, 10_000),
        ),
    )

    return f"INSERT categories category_id={category_id}"


def update_category(cursor):
    cursor.execute(
        """
        SELECT category_id
        FROM categories
        WHERE category_title LIKE %s
        ORDER BY RANDOM()
        LIMIT 1
        """,
        (f"%{RUN_MARKER}%",),
    )
    row = cursor.fetchone()

    if row is None:
        return insert_category(cursor)

    cursor.execute(
        """
        UPDATE categories
        SET category_title = %s
        WHERE category_id = %s
        """,
        (
            f"[{RUN_MARKER}] updated_category_{row['category_id']}_{int(time.time())}",
            row["category_id"],
        ),
    )

    return f"UPDATE categories category_id={row['category_id']}"



def cleanup_generated_data():
    marker_pattern = f"%{RUN_MARKER}%"

    with get_postgres_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM reviews WHERE description LIKE %s",
                (marker_pattern,),
            )
            cursor.execute(
                "DELETE FROM users WHERE user_hash_id LIKE %s",
                (marker_pattern,),
            )
            cursor.execute(
                "DELETE FROM products WHERE product_name LIKE %s",
                (marker_pattern,),
            )
            cursor.execute(
                "DELETE FROM vendors WHERE vendor_identifier LIKE %s",
                (marker_pattern,),
            )
            cursor.execute(
                "DELETE FROM categories WHERE category_title LIKE %s",
                (marker_pattern,),
            )
            cursor.execute(
                """
                DELETE FROM audit_log
                WHERE COALESCE(new_data::text, '') LIKE %s
                   OR COALESCE(old_data::text, '') LIKE %s
                """,
                (marker_pattern, marker_pattern),
            )

    print("Generated PostgreSQL rows and audit records were removed.")


ACTIONS = [
    insert_review,
    update_review,
    insert_user,
    update_user,
    insert_product,
    update_product,
    insert_vendor,
    update_vendor,
    insert_category,
    update_category,
]


def stop_handler(signum, frame):
    raise KeyboardInterrupt


def run():
    signal.signal(signal.SIGINT, stop_handler)
    signal.signal(signal.SIGTERM, stop_handler)

    print(
        f"Generating PostgreSQL activity every "
        f"{INTERVAL_SECONDS} second(s)."
    )
    print(f"Run marker: {RUN_MARKER}")
    print("Press Ctrl+C to stop and clean generated data.")

    try:
        while True:
            action = random.choice(ACTIONS)

            try:
                with get_postgres_connection() as connection:
                    with connection.cursor() as cursor:
                        message = action(cursor)

                print(
                    datetime.now().isoformat(timespec="seconds"),
                    message,
                )

            except Exception as error:
                print(
                    datetime.now().isoformat(timespec="seconds"),
                    "ERROR:",
                    error,
                )

            time.sleep(INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nStopping...")

    finally:
        try:
            cleanup_generated_data()
        except Exception as error:
            print("Cleanup failed:", error)


if __name__ == "__main__":
    run()