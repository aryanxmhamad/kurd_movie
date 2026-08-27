import sqlite3

DATABASE = "database.db"


def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def create_database():

    db = get_db()

    # Create the movies table if it doesn't exist
    db.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            year INTEGER NOT NULL,
            description TEXT NOT NULL,
            poster TEXT,
            video TEXT
        )
    """)

    # Check whether the "type" column already exists
    columns = db.execute(
        "PRAGMA table_info(movies)"
    ).fetchall()

    column_names = [column["name"] for column in columns]

    # Add type column to an existing database
    if "type" not in column_names:

        db.execute("""
            ALTER TABLE movies
            ADD COLUMN type TEXT NOT NULL DEFAULT 'Movie'
        """)

    db.commit()
    db.close()