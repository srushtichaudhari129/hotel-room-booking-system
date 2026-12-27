from datetime import date
from storage import save_data


def is_room_occupied(data, room_no):
    """Return True if the given room currently has an active booking."""
    return any(b["room_no"] == room_no for b in data["bookings"])


def find_room(data, room_no):
    """Find a room dictionary by room number, or return None."""
    for room in data["rooms"]:
        if room["room_no"] == room_no:
            return room
    return None


def find_booking(data, booking_id):
    """Find a booking dictionary by booking ID (case-insensitive), or return None."""
    target = booking_id.strip().upper()
    for booking in data["bookings"]:
        if booking["booking_id"].upper() == target:
            return booking
    return None


def view_rooms(data):
    """Display all hotel rooms with type, capacity, price, and status."""
    print("\n--- Hotel Rooms & Availability ---")
    print(f"{'Room':<8} {'Type':<12} {'Max Guests':<12} {'Price/Night':<14} {'Status':<10}")
    print("-" * 58)

    for room in data["rooms"]:
        status = "Occupied" if is_room_occupied(data, room["room_no"]) else "Available"
        print(
            f"{room['room_no']:<8} "
            f"{room['room_type']:<12} "
            f"{room['capacity']:<12} "
            f"{room['price_per_night']:<14} "
            f"{status:<10}"
        )


def book_room(data):
    """Check in a guest and create a new room booking if available."""
    view_rooms(data)
    print("\n--- Book a Room / Check-In ---")

    room_no = input("Enter room number: ").strip()
    room = find_room(data, room_no)
    if room is None:
        print("Error: Room not found.")
        return

    if is_room_occupied(data, room_no):
        print(f"Error: Room {room_no} is already occupied. Please choose another room.")
        return

    guest_name = input("Enter guest name: ").strip()
    if not guest_name:
        print("Error: Guest name cannot be empty.")
        return

    phone = input("Enter phone number: ").strip()
    if not phone:
        print("Error: Phone number cannot be empty.")
        return

    try:
        num_guests = int(input(f"Enter number of guests (max {room['capacity']}): ").strip())
        if num_guests <= 0 or num_guests > room["capacity"]:
            print(f"Error: Number of guests must be between 1 and {room['capacity']}.")
            return
    except ValueError:
        print("Error: Please enter a valid number for guests.")
        return

    try:
        nights = int(input("Enter number of nights: ").strip())
        if nights <= 0:
            print("Error: Number of nights must be at least 1.")
            return
    except ValueError:
        print("Error: Please enter a valid number for nights.")
        return

    paid_input = input("Payment completed now? (y/n): ").strip().lower()
    payment_status = "Paid" if paid_input == "y" else "Pending"

    booking_id = f"H{data['next_booking_num']:03d}"
    data["next_booking_num"] += 1

    total_bill = room["price_per_night"] * nights
    booking = {
        "booking_id": booking_id,
        "guest_name": guest_name,
        "phone": phone,
        "room_no": room_no,
        "room_type": room["room_type"],
        "num_guests": num_guests,
        "check_in": date.today().isoformat(),
        "nights": nights,
        "total_bill": total_bill,
        "payment_status": payment_status,
    }

    data["bookings"].append(booking)
    save_data(data)

    print("\nBooking confirmed!")
    print(f"  Booking ID : {booking_id}")
    print(f"  Guest      : {guest_name}")
    print(f"  Room       : {room_no} ({room['room_type']})")
    print(f"  Guests     : {num_guests}")
    print(f"  Stay       : {nights} night(s)")
    print(f"  Total Bill : {total_bill}")
    print(f"  Payment    : {payment_status}")


def print_bookings_table(bookings):
    """Print a list of bookings in a formatted table."""
    if not bookings:
        print("\nNo bookings found.")
        return

    print(
        f"\n{'ID':<6} {'Guest':<18} {'Phone':<13} {'Room':<6} "
        f"{'Guests':<7} {'Check-In':<12} {'Nights':<7} {'Bill':<9} {'Payment':<8}"
    )
    print("-" * 94)
    for b in bookings:
        print(
            f"{b['booking_id']:<6} "
            f"{b['guest_name']:<18} "
            f"{b['phone']:<13} "
            f"{b['room_no']:<6} "
            f"{b['num_guests']:<7} "
            f"{b['check_in']:<12} "
            f"{b['nights']:<7} "
            f"{b['total_bill']:<9} "
            f"{b['payment_status']:<8}"
        )


def view_bookings(data):
    """Display all active bookings."""
    print("\n--- Active Hotel Bookings ---")
    print_bookings_table(data["bookings"])


def search_booking(data):
    """Search bookings by booking ID, guest name, or room number."""
    query = input("\nSearch by Booking ID, Guest Name, or Room No: ").strip().lower()
    if not query:
        print("Error: Search text cannot be empty.")
        return

    results = [
        b for b in data["bookings"]
        if query in b["booking_id"].lower()
        or query in b["guest_name"].lower()
        or query == b["room_no"].lower()
    ]
    print(f"\n--- Search Results for '{query}' ---")
    print_bookings_table(results)


def update_payment_status(data):
    """Update a booking's payment status between Paid and Pending."""
    view_bookings(data)
    if not data["bookings"]:
        return

    booking_id = input("\nEnter Booking ID to update: ").strip()
    booking = find_booking(data, booking_id)
    if booking is None:
        print("Error: Booking ID not found.")
        return

    print(f"Current payment status for {booking['guest_name']} ({booking['booking_id']}): {booking['payment_status']}")
    choice = input("Set status to (1) Paid or (2) Pending: ").strip()

    if choice == "1":
        booking["payment_status"] = "Paid"
    elif choice == "2":
        booking["payment_status"] = "Pending"
    else:
        print("Error: Invalid choice.")
        return

    save_data(data)
    print(f"Updated {booking['booking_id']} payment status to {booking['payment_status']}.")


def checkout_booking(data):
    """Check out a guest, print the bill summary, and free the room."""
    view_bookings(data)
    if not data["bookings"]:
        return

    booking_id = input("\nEnter Booking ID to check out: ").strip()
    booking = find_booking(data, booking_id)
    if booking is None:
        print("Error: Booking ID not found.")
        return

    print("\n--- Check-Out Summary ---")
    print(f"  Booking ID : {booking['booking_id']}")
    print(f"  Guest      : {booking['guest_name']}")
    print(f"  Room       : {booking['room_no']} ({booking['room_type']})")
    print(f"  Nights     : {booking['nights']}")
    print(f"  Total Bill : {booking['total_bill']} ({booking['payment_status']})")

    confirm = input("Confirm check-out? (y/n): ").strip().lower()
    if confirm != "y":
        print("Check-out cancelled.")
        return

    data["bookings"].remove(booking)
    save_data(data)
    print(
        f"Checked out {booking['guest_name']} ({booking['booking_id']}). "
        f"Room {booking['room_no']} is now Available."
    )
