from app import get_db, init_db

def seed():
    init_db()
    with get_db() as conn:
        if conn.execute("SELECT COUNT(*) FROM movies").fetchone()[0]:
            print("Database already contains data; skipping seed.")
            return

        movies = [
            ("Interstellar", "English", 169, "Sci-Fi"),
            ("12th Fail", "Hindi", 147, "Drama"),
            ("The Dark Knight", "English", 152, "Action"),
        ]
        conn.executemany(
            "INSERT INTO movies(title, language, duration_minutes, genre) VALUES (?, ?, ?, ?)",
            movies
        )

        conn.execute(
            "INSERT INTO theatres(name, city, address) VALUES (?, ?, ?)",
            ("PVR Central", "Patiala", "Mall Road, Patiala")
        )
        theatre_id = conn.execute("SELECT id FROM theatres").fetchone()[0]

        seats = []
        for row in "ABC":
            for number in range(1, 9):
                seat_type = "PREMIUM" if row == "A" else "REGULAR"
                seats.append((theatre_id, f"{row}{number}", seat_type))
        conn.executemany(
            "INSERT INTO seats(theatre_id, seat_number, seat_type) VALUES (?, ?, ?)",
            seats
        )

        # Future sample showtimes; adjust these dates if running later.
        shows = [
            (1, theatre_id, "2027-01-15 18:30:00", 250.0),
            (2, theatre_id, "2027-01-15 21:30:00", 200.0),
            (3, theatre_id, "2027-01-16 18:00:00", 220.0),
        ]
        conn.executemany(
            "INSERT INTO shows(movie_id, theatre_id, show_time, price) VALUES (?, ?, ?, ?)",
            shows
        )
    print("Sample data inserted successfully.")

if __name__ == "__main__":
    seed()
