from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "theatre.db"

app = Flask(__name__)
app.secret_key = "change-this-secret-key"


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as conn:
        conn.executescript((BASE_DIR / "schema.sql").read_text())


@app.get("/")
def index():
    with get_db() as conn:
        shows = conn.execute("""
            SELECT s.id, m.title, m.language, m.duration_minutes,
                   t.name AS theatre_name, t.city, s.show_time, s.price,
                   (SELECT COUNT(*) FROM seats st WHERE st.theatre_id=t.id)
                   - (SELECT COUNT(*) FROM bookings b
                      WHERE b.show_id=s.id AND b.status='CONFIRMED') AS available_seats
            FROM shows s
            JOIN movies m ON m.id=s.movie_id
            JOIN theatres t ON t.id=s.theatre_id
            WHERE s.show_time >= datetime('now')
            ORDER BY s.show_time
        """).fetchall()
    return render_template("index.html", shows=shows)


@app.get("/shows/<int:show_id>")
def show_detail(show_id):
    with get_db() as conn:
        show = conn.execute("""
            SELECT s.*, m.title, m.language, m.duration_minutes,
                   t.name AS theatre_name, t.city
            FROM shows s
            JOIN movies m ON m.id=s.movie_id
            JOIN theatres t ON t.id=s.theatre_id
            WHERE s.id=?
        """, (show_id,)).fetchone()
        if not show:
            flash("Show not found.", "error")
            return redirect(url_for("index"))

        seats = conn.execute("""
            SELECT st.id, st.seat_number, st.seat_type,
                   CASE WHEN b.id IS NULL THEN 0 ELSE 1 END AS booked
            FROM seats st
            JOIN shows s ON s.theatre_id=st.theatre_id
            LEFT JOIN bookings b
              ON b.seat_id=st.id AND b.show_id=s.id AND b.status='CONFIRMED'
            WHERE s.id=?
            ORDER BY st.seat_number
        """, (show_id,)).fetchall()
    return render_template("show.html", show=show, seats=seats)


@app.post("/book")
def book():
    show_id = request.form.get("show_id", type=int)
    seat_id = request.form.get("seat_id", type=int)
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()

    if not all([show_id, seat_id, name, email]):
        flash("Please complete all fields and select a seat.", "error")
        return redirect(url_for("show_detail", show_id=show_id or 1))

    conn = get_db()
    try:
        # Acquire a write lock before checking availability. This serializes
        # competing booking transactions and avoids check-then-insert races.
        conn.execute("BEGIN IMMEDIATE")

        show = conn.execute(
            "SELECT id, theatre_id FROM shows WHERE id=?", (show_id,)
        ).fetchone()
        seat = conn.execute(
            "SELECT id, theatre_id FROM seats WHERE id=?", (seat_id,)
        ).fetchone()

        if not show or not seat or show["theatre_id"] != seat["theatre_id"]:
            raise ValueError("That seat does not belong to this show's theatre.")

        customer = conn.execute(
            "SELECT id FROM customers WHERE email=?", (email,)
        ).fetchone()
        if customer:
            customer_id = customer["id"]
            conn.execute("UPDATE customers SET full_name=? WHERE id=?",
                         (name, customer_id))
        else:
            cur = conn.execute(
                "INSERT INTO customers(full_name, email) VALUES (?, ?)",
                (name, email)
            )
            customer_id = cur.lastrowid

        conn.execute("""
            INSERT INTO bookings(show_id, seat_id, customer_id, status)
            VALUES (?, ?, ?, 'CONFIRMED')
        """, (show_id, seat_id, customer_id))

        booking_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.commit()
        flash(f"Booking confirmed! Your booking reference is #{booking_id}.", "success")
    except sqlite3.IntegrityError:
        conn.rollback()
        flash("Sorry, this seat has just been booked. Please choose another seat.", "error")
    except (ValueError, sqlite3.Error) as exc:
        conn.rollback()
        flash(str(exc) if isinstance(exc, ValueError) else "Booking could not be completed.", "error")
    finally:
        conn.close()

    return redirect(url_for("show_detail", show_id=show_id))


@app.get("/bookings")
def bookings():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT b.id, b.status, b.booked_at, c.full_name, c.email,
                   m.title, t.name AS theatre_name, s.show_time, st.seat_number
            FROM bookings b
            JOIN customers c ON c.id=b.customer_id
            JOIN shows s ON s.id=b.show_id
            JOIN movies m ON m.id=s.movie_id
            JOIN theatres t ON t.id=s.theatre_id
            JOIN seats st ON st.id=b.seat_id
            ORDER BY b.booked_at DESC
        """).fetchall()
    return render_template("bookings.html", bookings=rows)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
