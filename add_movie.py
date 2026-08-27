   from models import get_db


db = get_db()

db.execute("""
    INSERT INTO movies
    (title, year, description, poster, video)
    VALUES (?, ?, ?, ?, ?)
""", (
    "My First Movie",
    2026,
    "This is our first movie on Kurd Movie.",
    "movie1.jpg",
    ""
))

db.commit()
db.close()

print("Movie added successfully!")