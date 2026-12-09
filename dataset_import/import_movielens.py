
"""
Import the MovieLens 100K dataset into the Movie Rating System database.

Expected dataset files:
    ml-100k/u.data
    ml-100k/u.item
    ml-100k/u.genre

Install dependency:
    pip install mysql-connector-python
"""

import os
import csv
import hashlib
import mysql.connector
from datetime import datetime


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "movie_rating_system_final"),
}

# Change this if your extracted MovieLens folder is elsewhere.
DATASET_DIR = os.getenv("MOVIELENS_DIR", "ml-100k")


def connect_to_database():
    """Connect to the MySQL database."""
    return mysql.connector.connect(**DB_CONFIG)


# --------------------------------------------------
# IMPORT GENRES
# --------------------------------------------------

def import_genres(cursor):
    """Import the 19 MovieLens genres and build a genre ID map."""

    genre_map = {}

    with open(
        os.path.join(DATASET_DIR, "u.genre"),
        encoding="latin-1"
    ) as file:

        reader = csv.reader(file, delimiter="|")

        for row in reader:
            if len(row) < 2 or not row[0]:
                continue

            genre_name = row[0]
            cursor.execute(
                """
                INSERT INTO GENRE (genre_name)
                VALUES (%s)
                ON DUPLICATE KEY UPDATE genre_name = VALUES(genre_name)
                """,
                (genre_name,)
            )

            cursor.execute(
                "SELECT genre_id FROM GENRE WHERE genre_name = %s",
                (genre_name,)
            )

            genre_map[genre_name] = cursor.fetchone()[0]

    print(f"Imported {len(genre_map)} genres.")
    return genre_map


# --------------------------------------------------
# IMPORT MOVIES
# --------------------------------------------------

def import_movies(cursor, genre_map):
    """Import movie information and movie-genre relationships."""

    movie_count = 0
    genre_relationship_count = 0

    with open(
        os.path.join(DATASET_DIR, "u.item"),
        encoding="latin-1"
    ) as file:

        reader = csv.reader(file, delimiter="|")

        for row in reader:
            movie_id = int(row[0])
            title = row[1]

            release_date = None
            if row[2].strip():
                try:
                    release_date = datetime.strptime(
                        row[2], "%d-%b-%Y"
                    ).date()
                except ValueError:
                    release_date = None

            cursor.execute(
                """
                INSERT IGNORE INTO MOVIE
                    (movie_id, title, release_date)
                VALUES (%s, %s, %s)
                """,
                (movie_id, title, release_date)
            )

            movie_count += 1

            # MovieLens stores 19 genre flags after its metadata.
            for index, genre_name in enumerate(genre_map):
                if row[5 + index] == "1":
                    genre_id = genre_map[genre_name]

                    cursor.execute(
                        """
                        INSERT IGNORE INTO HAS_GENRE
                            (movie_id, genre_id)
                        VALUES (%s, %s)
                        """,
                        (movie_id, genre_id)
                    )

                    genre_relationship_count += 1

    print(f"Imported {movie_count} movies.")
    print(
        f"Processed {genre_relationship_count} "
        "movie-genre relationships."
    )


# --------------------------------------------------
# IMPORT USERS
# --------------------------------------------------

def import_users(cursor):
    """Import MovieLens user IDs as synthetic database accounts."""

    user_ids = set()

    with open(
        os.path.join(DATASET_DIR, "u.data"),
        encoding="latin-1"
    ) as file:

        reader = csv.reader(file, delimiter="\t")

        for row in reader:
            user_ids.add(int(row[0]))

    for user_id in sorted(user_ids):
        username = f"movielens_user_{user_id}"
        email = f"movielens_user_{user_id}@example.com"

        # These imported accounts are dataset records, not login accounts.
        placeholder_hash = hashlib.sha256(
            f"movielens-import-{user_id}".encode()
        ).hexdigest()

        cursor.execute(
            """
            INSERT IGNORE INTO `USER`
                (user_id, username, email, password_hash, role)
            VALUES (%s, %s, %s, %s, 'user')
            """,
            (user_id, username, email, placeholder_hash)
        )

    print(f"Imported {len(user_ids)} users.")


# --------------------------------------------------
# IMPORT RATINGS
# --------------------------------------------------

def import_ratings(cursor):
    """Import user ratings and convert timestamps into dates."""

    rating_count = 0

    with open(
        os.path.join(DATASET_DIR, "u.data"),
        encoding="latin-1"
    ) as file:

        reader = csv.reader(file, delimiter="\t")

        for row in reader:
            user_id = int(row[0])
            movie_id = int(row[1])
            rating_value = int(row[2])
            timestamp = int(row[3])

            rating_date = datetime.fromtimestamp(
                timestamp
            ).date()

            cursor.execute(
                """
                INSERT IGNORE INTO RATES
                    (user_id, movie_id, rating_value, rating_date)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, movie_id, rating_value, rating_date)
            )

            rating_count += 1

    print(f"Imported {rating_count} ratings.")


# --------------------------------------------------
# MAIN IMPORT PROCESS
# --------------------------------------------------

def main():
    connection = None

    try:
        connection = connect_to_database()
        cursor = connection.cursor()

        print("Starting MovieLens 100K import...\n")

        genre_map = import_genres(cursor)
        import_movies(cursor, genre_map)
        import_users(cursor)
        import_ratings(cursor)

        connection.commit()

        print("\nMovieLens import completed successfully!")

    except Exception as error:
        if connection:
            connection.rollback()

        print(f"\nImport failed: {error}")
        raise

    finally:
        if connection:
            cursor.close()
            connection.close()


if __name__ == "__main__":
    main()
