from storage import load_data
from hotel import (
    view_rooms,
    book_room,
    view_bookings,
    search_booking,
    update_payment_status,
    checkout_booking,
)


def show_menu():
    print("\n=============================")
    print("  HOTEL ROOM BOOKING SYSTEM  ")
    print("=============================")
    print("1. View Rooms & Availability")
    print("2. Book a Room / Check-In")
    print("3. View All Bookings")
    print("4. Search Booking")
    print("5. Update Payment Status")
    print("6. Check-Out")
    print("7. Exit")


def main():
    data = load_data()

    while True:
        show_menu()
        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            view_rooms(data)
        elif choice == "2":
            book_room(data)
        elif choice == "3":
            view_bookings(data)
        elif choice == "4":
            search_booking(data)
        elif choice == "5":
            update_payment_status(data)
        elif choice == "6":
            checkout_booking(data)
        elif choice == "7":
            print("Thank you for using Hotel Room Booking System. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
