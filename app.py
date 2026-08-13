from flask import Flask, render_template
from models import create_database

app = Flask(__name__)

create_database()


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)