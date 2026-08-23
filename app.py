from flask import Flask, render_template, request, redirect, url_for
from models import create_database, get_db
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Upload folders
IMAGE_FOLDER = "static/images"
VIDEO_FOLDER = "static/videos"

app.config["IMAGE_FOLDER"] = IMAGE_FOLDER
app.config["VIDEO_FOLDER"] = VIDEO_FOLDER

# Create folders if they don't exist
os.makedirs(IMAGE_FOLDER, exist_ok=True)
os.makedirs(VIDEO_FOLDER, exist_ok=True)

# Create database
create_database()


# =========================
# HOME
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
# ADMIN
# =========================

@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        title = request.form["title"]
        year = request.form["year"]
        description = request.form["description"]

        # -------------------------
        # POSTER
        # -------------------------

        poster_file = request.files.get("poster")

        poster_filename = ""

        if poster_file and poster_file.filename:

            poster_filename = secure_filename(
                poster_file.filename
            )

            poster_file.save(
                os.path.join(
                    app.config["IMAGE_FOLDER"],
                    poster_filename
                )
            )

        # -------------------------
        # VIDEO
        # -------------------------

        video_file = request.files.get("video")

        video_filename = ""

        if video_file and video_file.filename:

            video_filename = secure_filename(
                video_file.filename
            )

            video_file.save(
                os.path.join(
                    app.config["VIDEO_FOLDER"],
                    video_filename
                )
            )

        # -------------------------
        # DATABASE
        # -------------------------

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
                video_filename
            )
        )

        db.commit()
        db.close()

        return redirect(url_for("home"))

    return render_template("admin.html")


# =========================
# START SERVER
# =========================

if __name__ == "__main__":
    app.run(debug=True)