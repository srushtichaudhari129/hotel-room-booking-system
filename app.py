import json
import os
import re
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from hotel import find_booking, find_room, is_room_occupied
from storage import load_data, save_data

BASE_DIR = Path(__file__).resolve().parent
INDEX_FILE = BASE_DIR / "web" / "index.html"
PORT = int(os.environ.get("PORT", "8000"))


def build_payload(data):
    rooms = []
    for room in data["rooms"]:
        occupied = is_room_occupied(data, room["room_no"])
        rooms.append({
            **room,
            "status": "Occupied" if occupied else "Available",
        })

    available_count = sum(1 for r in rooms if r["status"] == "Available")
    occupied_count = len(rooms) - available_count
    total_revenue = sum(b["total_bill"] for b in data["bookings"])
    paid_revenue = sum(b["total_bill"] for b in data["bookings"] if b["payment_status"] == "Paid")

    return {
        "rooms": rooms,
        "bookings": data["bookings"],
        "stats": {
            "total_rooms": len(rooms),
            "available": available_count,
            "occupied": occupied_count,
            "active_bookings": len(data["bookings"]),
            "total_revenue": total_revenue,
            "paid_revenue": paid_revenue,
        },
    }


class HotelRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[Web] {self.address_string()} - {format % args}")

    def send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            if not INDEX_FILE.exists():
                self.send_json(404, {"error": "Frontend file not found."})
                return
            html = INDEX_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if parsed.path == "/api/data":
            data = load_data()
            self.send_json(200, build_payload(data))
            return

        self.send_json(404, {"error": "Not found."})

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/bookings":
            self.send_json(404, {"error": "Not found."})
            return

        try:
            body = self.read_json_body()
        except json.JSONDecodeError:
            self.send_json(400, {"error": "Invalid JSON body."})
            return

        data = load_data()
        room_no = str(body.get("room_no", "")).strip()
        room = find_room(data, room_no)
        if room is None:
            self.send_json(404, {"error": "Room not found."})
            return

        if is_room_occupied(data, room_no):
            self.send_json(409, {"error": f"Room {room_no} is already occupied."})
            return

        guest_name = str(body.get("guest_name", "")).strip()
        phone = str(body.get("phone", "")).strip()
        if not guest_name:
            self.send_json(400, {"error": "Guest name is required."})
            return
        if not phone:
            self.send_json(400, {"error": "Phone number is required."})
            return

        try:
            num_guests = int(body.get("num_guests", 0))
            nights = int(body.get("nights", 0))
        except (TypeError, ValueError):
            self.send_json(400, {"error": "Guests and nights must be valid numbers."})
            return

        if num_guests < 1 or num_guests > room["capacity"]:
            self.send_json(400, {"error": f"Guests must be between 1 and {room['capacity']}."})
            return
        if nights < 1:
            self.send_json(400, {"error": "Nights must be at least 1."})
            return

        payment_status = body.get("payment_status", "Pending")
        if payment_status not in ("Paid", "Pending"):
            payment_status = "Pending"

        booking_id = f"H{data['next_booking_num']:03d}"
        data["next_booking_num"] += 1
        booking = {
            "booking_id": booking_id,
            "guest_name": guest_name,
            "phone": phone,
            "room_no": room_no,
            "room_type": room["room_type"],
            "num_guests": num_guests,
            "check_in": date.today().isoformat(),
            "nights": nights,
            "total_bill": room["price_per_night"] * nights,
            "payment_status": payment_status,
        }

        data["bookings"].append(booking)
        save_data(data)
        self.send_json(201, {"booking": booking, "data": build_payload(data)})

    def do_PATCH(self):
        parsed = urlparse(self.path)
        match = re.fullmatch(r"/api/bookings/([A-Za-z0-9_-]+)", parsed.path)
        if not match:
            self.send_json(404, {"error": "Not found."})
            return

        booking_id = match.group(1)
        try:
            body = self.read_json_body()
        except json.JSONDecodeError:
            self.send_json(400, {"error": "Invalid JSON body."})
            return

        data = load_data()
        booking = find_booking(data, booking_id)
        if booking is None:
            self.send_json(404, {"error": "Booking not found."})
            return

        new_status = body.get("payment_status")
        if new_status not in ("Paid", "Pending"):
            self.send_json(400, {"error": "payment_status must be 'Paid' or 'Pending'."})
            return

        booking["payment_status"] = new_status
        save_data(data)
        self.send_json(200, {"booking": booking, "data": build_payload(data)})

    def do_DELETE(self):
        parsed = urlparse(self.path)
        match = re.fullmatch(r"/api/bookings/([A-Za-z0-9_-]+)", parsed.path)
        if not match:
            self.send_json(404, {"error": "Not found."})
            return

        booking_id = match.group(1)
        data = load_data()
        booking = find_booking(data, booking_id)
        if booking is None:
            self.send_json(404, {"error": "Booking not found."})
            return

        data["bookings"].remove(booking)
        save_data(data)
        self.send_json(200, {"removed": booking, "data": build_payload(data)})


def run():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), HotelRequestHandler)
    print(f"Hotel Room Booking System running at http://127.0.0.1:{PORT}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run()
