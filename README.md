# Hotel Room Booking System (Python CLI + Web Frontend)

A simple, beginner-friendly **Hotel Room Booking System** built using pure Python (no external libraries required). It includes **both a CLI menu and a web frontend** sharing the same JSON database.

---

## Project Structure

```text
hotel-room-booking-system/
├── main.py                  # Interactive CLI menu
├── app.py                   # Built-in Python web server + JSON API
├── hotel.py                 # Core booking logic (CRUD + availability + billing)
├── storage.py               # JSON load and save helper functions
├── web/
│   └── index.html           # Responsive web frontend dashboard
├── data/
│   └── hotel_data.json      # Room list and active bookings
└── README.md                # Setup and explanation guide
```

---

## How to Run

Make sure Python 3.8+ is installed.

### Option 1: Web Frontend (Recommended for demo)
```bash
python app.py
```
Then open `http://127.0.0.1:8000` in your browser.

### Option 2: Command-Line App (CLI)
```bash
python main.py
```

---

## Features

1. **View Rooms & Availability** — Lists `Standard`, `Deluxe`, and `Suite` rooms with max guests, price per night, and `Available` / `Occupied` status.
2. **Book a Room / Check-In** — Prevents double-booking, checks guest count against room capacity, calculates stay bill (`price_per_night × nights`), and stores payment status (`Paid` / `Pending`).
3. **View All Bookings** — Shows active guest bookings with live search by Booking ID, Guest Name, or Room Number.
4. **Update Payment Status** — Switch payment status between `Paid` and `Pending`.
5. **Check-Out** — Displays a summary, removes the booking, and makes the room `Available` again.

---

## How to Explain This Project (Viva / Presentation Guide)

1. **Shared Business Logic (`hotel.py` + `storage.py`)**
   - Both the CLI (`main.py`) and the web server (`app.py`) reuse the same room lookup, occupancy check, and JSON storage functions.
2. **Core Rules**
   - **No double-booking:** `is_room_occupied()` checks if the `room_no` already exists in active `bookings`.
   - **Capacity check:** Ensures `1 <= num_guests <= room["capacity"]`.
   - **Bill calculation:** `total_bill = price_per_night * nights`.
3. **Web API Endpoints (`app.py`)**
   - `GET /api/data` — Fetch rooms, bookings, and summary stats
   - `POST /api/bookings` — Create a new booking
   - `PATCH /api/bookings/<id>` — Update payment status
   - `DELETE /api/bookings/<id>` — Check out a guest
4. **Zero External Dependencies**
   - Uses only Python's standard library (`http.server`, `json`, `pathlib`, `datetime`).
