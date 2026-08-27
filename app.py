from flask import Flask, render_template, request, redirect, url_for, session
from models import create_database, get_db
import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)

# =========================
# APP SETTINGS
# =========================

app.secret_key = "change-this-secret-key"

IMAGE_FOLDER = "static/images"
VIDEO_FOLDER = "static/videos"

app.config["IMAGE_FOLDER"] = IMAGE_FOLDER
app.config["VIDEO_FOLDER"] = VIDEO_FOLDER

os.makedirs(IMAGE_FOLDER, exist_ok=True)
os.makedirs(VIDEO_FOLDER, exist_ok=True)

create_database()


# =========================
# HOME
# =========================

@app.route("/")
def home():

    search = request.args.get("search", "").strip()

    db = get_db()

    if search:

        movies = db.execute(
            """
            SELECT * FROM movies
            WHERE title LIKE ?
            ORDER BY id DESC
            """,
            ("%" + search + "%",)
        ).fetchall()

    else:

        movies = db.execute(
            """
            SELECT * FROM movies
            ORDER BY id DESC
            """
        ).fetchall()

    db.close()

    return render_template(
        "index.html",
        movies=movies,
        search=search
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
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":

            session["admin_logged_in"] = True

            return redirect(url_for("admin"))

        return render_template(
            "login.html",
            error="Invalid username or password"
        )

    return render_template("login.html")


# =========================
# ADMIN DASHBOARD + ADD MOVIE
# =========================

@app.route("/admin", methods=["GET", "POST"])
def admin():

    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    if request.method == "POST":

        title = request.form["title"]
        year = request.form["year"]
        description = request.form["description"]
        content_type = request.form["type"]
        # Poster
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

        # Video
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

        # Database
        db = get_db()

        db.execute(
            """
            INSERT INTO movies
            (title, year, description, poster, video,type)
            VALUES (?, ?, ?, ?, ?,?)
            """,
            (
                title,
                year,
                description,
                poster_filename,
                video_filename,
                content_type
            )
        )

        db.commit()
        db.close()

        return redirect(url_for("admin"))

    # Get all movies for dashboard
    db = get_db()

    movies = db.execute(
        "SELECT * FROM movies ORDER BY id DESC"
    ).fetchall()

    db.close()

    return render_template(
        "admin.html",
        movies=movies
    )


# =========================
# EDIT MOVIE
# =========================

@app.route("/admin/edit/<int:movie_id>", methods=["GET", "POST"])
def edit_movie(movie_id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    db = get_db()

    movie = db.execute(
        "SELECT * FROM movies WHERE id = ?",
        (movie_id,)
    ).fetchone()

    if movie is None:
        db.close()
        return "Movie not found", 404

    if request.method == "POST":

        title = request.form["title"]
        year = request.form["year"]
        description = request.form["description"]

        old_poster = movie["poster"]
        old_video = movie["video"]

        poster_filename = old_poster
        video_filename = old_video

        # New poster
        poster_file = request.files.get("poster")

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

            # Delete old poster
            if old_poster:
                old_path = os.path.join(
                    app.config["IMAGE_FOLDER"],
                    old_poster
                )

                if os.path.exists(old_path):
                    os.remove(old_path)

        # New video
        video_file = request.files.get("video")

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

            # Delete old video
            if old_video:
                old_path = os.path.join(
                    app.config["VIDEO_FOLDER"],
                    old_video
                )

                if os.path.exists(old_path):
                    os.remove(old_path)

        db.execute(
            """
            UPDATE movies
            SET title = ?,
                year = ?,
                description = ?,
                poster = ?,
                video = ?
            WHERE id = ?
            """,
            (
                title,
                year,
                description,
                poster_filename,
                video_filename,
                movie_id
            )
        )

        db.commit()
        db.close()

        return redirect(url_for("admin"))

    db.close()

    return render_template(
        "edit_movie.html",
        movie=movie
    )


# =========================
# DELETE MOVIE
# =========================

@app.route("/admin/delete/<int:movie_id>", methods=["POST"])
def delete_movie(movie_id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    db = get_db()

    movie = db.execute(
        "SELECT * FROM movies WHERE id = ?",
        (movie_id,)
    ).fetchone()

    if movie is None:
        db.close()
        return "Movie not found", 404

    # Delete poster
    if movie["poster"]:

        poster_path = os.path.join(
            app.config["IMAGE_FOLDER"],
            movie["poster"]
        )

        if os.path.exists(poster_path):
            os.remove(poster_path)

    # Delete video
    if movie["video"]:

        video_path = os.path.join(
            app.config["VIDEO_FOLDER"],
            movie["video"]
        )

        if os.path.exists(video_path):
            os.remove(video_path)

    # Delete database record
    db.execute(
        "DELETE FROM movies WHERE id = ?",
        (movie_id,)
    )

    db.commit()
    db.close()

    return redirect(url_for("admin"))


# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():

    session.pop("admin_logged_in", None)

    return redirect(url_for("login"))


# =========================
# START SERVER
# =========================

if __name__ == "__main__":
    app.run(debug=True)