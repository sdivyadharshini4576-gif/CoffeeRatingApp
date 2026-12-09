
from flask import Flask, render_template, redirect, url_for, abort
import sqlite3

app = Flask(__name__)

DATABASE = "database.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            votes INTEGER DEFAULT 0
        )
    """)

    count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]

    if count == 0:
        coffees = [
            ("Espresso",),
            ("Cappuccino",),
            ("Latte",),
            ("Mocha",),
            ("Americano",),
            ("Cold Coffee",)
        ]
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)", coffees
        )

    conn.commit()
    conn.close()


@app.route("/")
def home():
    conn = get_db()
    items = conn.execute(
        "SELECT * FROM items ORDER BY votes DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", items=items)


@app.route("/items/<int:item_id>/vote", methods=["POST"])
def vote(item_id):
    conn = get_db()

    cursor = conn.execute(
        "UPDATE items SET votes = votes + 1 WHERE id = ?",
        (item_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        abort(404)

    return redirect(url_for("home"))


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
