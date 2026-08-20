from flask import Flask, render_template, request, redirect, url_for
from models import create_database, get_db
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Folder for uploaded posters
UPLOAD_FOLDER = "static/images"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Make sure the images folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Create database/tables
create_database()


# =========================
# HOME PAGE
# =========================

@app.route("/")
def home():

    db = get_db()

    movies = db.execute(
        "SELECT * FROM movies"
    ).fetchall()

    db.close()

    return render_template(
        "index.html",
        movies=movies
    )


# =========================
# MOVIE DETAILS
# =========================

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

    return render_template(
        "movie.html",
        movie=movie
    )


# =========================
# ADMIN PAGE
# =========================

@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        # Get information from form
        title = request.form["title"]
        year = request.form["year"]
        description = request.form["description"]
        video = request.form["video"]

        # Get uploaded poster
        poster_file = request.files.get("poster")

        poster_filename = ""

        # Save poster
        if poster_file and poster_file.filename:

            poster_filename = secure_filename(
                poster_file.filename
            )

            poster_file.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    poster_filename
                )
            )

        # Save movie to database
        db = get_db()

        db.execute(
            """
            INSERT INTO movies
            (title, year, description, poster, video)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                title,
                year,
                description,
                poster_filename,
                video
            )
        )

        db.commit()
        db.close()

        # Go back to homepage
        return redirect(url_for("home"))

    # Show admin page
    return render_template("admin.html")


# =========================
# START FLASK
# =========================

if __name__ == "__main__":
    app.run(debug=True)