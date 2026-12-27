import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "hotel_data.json"

DEFAULT_DATA = {
    "next_booking_num": 1,
    "rooms": [
        {"room_no": "101", "room_type": "Standard", "capacity": 2, "price_per_night": 1500},
        {"room_no": "102", "room_type": "Standard", "capacity": 2, "price_per_night": 1500},
        {"room_no": "201", "room_type": "Deluxe", "capacity": 3, "price_per_night": 2500},
        {"room_no": "202", "room_type": "Deluxe", "capacity": 3, "price_per_night": 2500},
        {"room_no": "301", "room_type": "Suite", "capacity": 4, "price_per_night": 4500},
        {"room_no": "302", "room_type": "Suite", "capacity": 4, "price_per_night": 4500},
    ],
    "bookings": [],
}


def load_data():
    """Load hotel rooms and bookings from JSON. Creates default file if missing."""
    if not DATA_FILE.exists():
        save_data(DEFAULT_DATA)
        return json.loads(json.dumps(DEFAULT_DATA))

    try:
        content = DATA_FILE.read_text(encoding="utf-8")
        return json.loads(content)
    except (json.JSONDecodeError, OSError):
        print("Warning: Could not read data file. Loading default room setup.")
        return json.loads(json.dumps(DEFAULT_DATA))


def save_data(data):
    """Save hotel rooms and bookings to the JSON file."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
