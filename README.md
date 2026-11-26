# ReelBook — Theatre Management System

A compact DBMS project demonstrating a normalized relational schema and a minimal web interface for theatre show discovery and seat booking.

## Features

- Six core entities: `movies`, `shows`, `theatres`, `seats`, `customers`, `bookings`
- Movie/show listing and scheduling data
- Customer creation and lookup by unique email
- Seat availability by show
- Booking records and a simple admin-style booking view
- Foreign keys, check constraints, unique constraints, and indexes
- Transaction-safe seat booking using SQLite `BEGIN IMMEDIATE`
- Database-level `UNIQUE(show_id, seat_id)` constraint to prevent duplicate confirmed seat allocations

## Tech stack

- Python 3
- Flask
- SQLite
- HTML, CSS, Jinja templates

## Run locally

```bash
# 1. Clone the repository
git clone https://github.com/YOUR-USERNAME/theatre-management-system.git
cd theatre-management-system

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate       # macOS/Linux
# .venv\Scripts\activate        # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create and populate the database
python seed.py

# 5. Start the application
python app.py
```

Open http://127.0.0.1:5000.

The demo seed data uses show dates in January 2027. Edit the dates in `seed.py` if you are running the project after those dates.

## Database design

```text
MOVIES 1 ─── * SHOWS * ─── 1 THEATRES
                         |
                         | theatre_id
                         v
                    SEATS 1 ─── * BOOKINGS * ─── 1 CUSTOMERS
```

A theatre owns multiple seats. A show belongs to one movie and one theatre. A booking references one show, one seat, and one customer.

### Key integrity rules

- `customers.email` is unique.
- `(theatre_id, seat_number)` is unique in `seats`.
- `(theatre_id, show_time)` is unique in `shows` to avoid two shows starting at the same time in one theatre.
- `(show_id, seat_id)` is unique in `bookings`, preventing the same seat from being booked twice for one show.
- Foreign keys enforce valid relationships.

## Concurrency and booking correctness

The booking route starts a SQLite `BEGIN IMMEDIATE` transaction before validating and inserting a booking. This obtains a reserved write lock, so competing writers are serialized. The unique `(show_id, seat_id)` constraint is the final database-level safeguard against duplicate seat allocation.

This is a small single-database demonstration. SQLite serializes writers and is suitable for this portfolio-scale project; a high-traffic production booking platform would typically use a server database such as PostgreSQL, explicit seat-locking/hold expiry, authentication, payment integration, and production deployment controls.

## Project structure

```text
theatre-management-system/
├── app.py
├── schema.sql
├── seed.py
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── show.html
│   └── bookings.html
└── static/
    └── style.css
```

## Suggested screenshots for GitHub

Capture:
1. Upcoming shows page
2. Seat selection page with available and booked seats
3. Booking confirmation message
4. Booking records page

Add them to a `screenshots/` folder and embed them here using Markdown.

## Limitations / future improvements

- No login or role-based access control
- No payment gateway
- No cancellation/refund workflow in the UI
- No show-time overlap calculation based on movie duration
- Demo uses SQLite; PostgreSQL would be preferable for a multi-instance deployment
- Booking reference is an integer ID, not a secure public token

These are deliberate scope limits for a small academic DBMS showcase.
