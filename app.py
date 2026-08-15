from flask import Flask, render_template
from models import create_database, get_db

app = Flask(__name__)

create_database()


@app.route("/")
def home():
    db = get_db()

    movies = db.execute(
        "SELECT * FROM movies"
    ).fetchall()

    db.close()

    return render_template("index.html", movies=movies)


@app.route("/movie/<int:movie_id>")
def movie_details(movie_id):
    db = get_db()

    movie = db.execute(
        "SELECT * FROM movies WHERE id = ?",
        (movie_id,)
    ).fetchone()

    db.close()

    if movie is None:
        return "Movie not found", 404

    return render_template("movie.html", movie=movie)

@app.route("/admin")
def admin():
    return render_template("admin.html")

if __name__ == "__main__":
    app.run(debug=True)