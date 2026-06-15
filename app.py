#!/usr/bin/env python3
"""
================================================================
              MOVIE TICKET BOOKING SYSTEM (CLI)
================================================================
A fully hardcoded, terminal-based booking system.

Features
  - Register / Login (username + password)
  - View movies (movie ID, rating, showtimes, price)
  - View available seats for a show
  - Book seats  (asks: movie ID -> time -> seat number)
  - Card payment (card number must be exactly 12 digits)
  - Booking ID generated for every booking
  - My Bookings
  - Cancel booking (by booking ID, frees the seats)
  - Admin: Add movie, Add seats, View all bookings

Default accounts (hardcoded):
  admin  / admin123   (administrator)
  pranav / pass123     (regular user)
================================================================
"""

import sys

# ---------------------------------------------------------------------------
# Hardcoded data
# ---------------------------------------------------------------------------
users = {
    "admin":  {"password": "admin123", "is_admin": True},
    "pranav": {"password": "pass123",  "is_admin": False},
}


def make_seats(n):
    """Create a seat map {seat_number: None}. None = available, else username."""
    return {i: None for i in range(1, n + 1)}


movies = {
    1: {"title": "Inception",       "genre": "Sci-Fi", "rating": 8.8, "price": 250,
        "shows": {"10:00": make_seats(20), "14:00": make_seats(20), "18:00": make_seats(20)}},
    2: {"title": "The Dark Knight", "genre": "Action", "rating": 9.0, "price": 300,
        "shows": {"11:00": make_seats(20), "15:00": make_seats(20), "20:00": make_seats(20)}},
    3: {"title": "Interstellar",    "genre": "Sci-Fi", "rating": 8.6, "price": 280,
        "shows": {"12:00": make_seats(20), "16:00": make_seats(20), "21:00": make_seats(20)}},
}

bookings = {}            # booking_id -> booking record
_booking_counter = [1000]
_next_movie_id = [4]


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def prompt(text):
    """Safe input wrapper that exits cleanly on EOF / Ctrl-C."""
    try:
        return input(text).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nExiting. Goodbye!")
        sys.exit(0)


def pause():
    prompt("\nPress Enter to continue...")


def line(char="-", n=60):
    print(char * n)


def new_booking_id():
    _booking_counter[0] += 1
    return "BK" + str(_booking_counter[0])


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
def register():
    line("=")
    print("                  REGISTER")
    line("=")
    username = prompt("Choose a username: ")
    if not username:
        print("Username cannot be empty.")
        return
    if username in users:
        print("That username already exists. Try logging in.")
        return
    password = prompt("Choose a password: ")
    if not password:
        print("Password cannot be empty.")
        return
    users[username] = {"password": password, "is_admin": False}
    print(f"\nAccount '{username}' created successfully! You can log in now.")


def login():
    line("=")
    print("                    LOGIN")
    line("=")
    username = prompt("Username: ")
    password = prompt("Password: ")
    account = users.get(username)
    if account and account["password"] == password:
        print(f"\nWelcome, {username}!")
        return username, account["is_admin"]
    print("\nInvalid username or password.")
    return None, False


# ---------------------------------------------------------------------------
# Movie / seat display
# ---------------------------------------------------------------------------
def view_movies():
    line("=")
    print("                  NOW SHOWING")
    line("=")
    if not movies:
        print("No movies available.")
        return
    for mid, m in movies.items():
        times = ", ".join(m["shows"].keys())
        print(f"  Movie ID {mid}: {m['title']}")
        print(f"      Genre : {m['genre']}   Rating: {m['rating']}/10   Price: Rs.{m['price']}")
        print(f"      Shows : {times}")
        line()


def show_seat_map(seats):
    """Print seats in rows of 10. [n] = available, [X] = booked."""
    print("\n  Screen this way")
    print("  " + "=" * 40)
    cells = []
    for num in sorted(seats):
        cells.append(f"[{num:>2}]" if seats[num] is None else "[ X]")
    for i in range(0, len(cells), 10):
        print("  " + " ".join(cells[i:i + 10]))
    available = [n for n, who in seats.items() if who is None]
    print(f"\n  Available seats: {len(available)} -> {available}")


def view_available_seats():
    view_movies()
    mid = prompt("\nEnter Movie ID to view seats: ")
    if not mid.isdigit() or int(mid) not in movies:
        print("Invalid Movie ID.")
        return
    movie = movies[int(mid)]
    print(f"\nShowtimes for '{movie['title']}': {', '.join(movie['shows'].keys())}")
    time = prompt("Enter showtime: ")
    if time not in movie["shows"]:
        print("Invalid showtime.")
        return
    show_seat_map(movie["shows"][time])


# ---------------------------------------------------------------------------
# Payment
# ---------------------------------------------------------------------------
def process_payment(amount):
    """Card payment. Card number must be exactly 12 digits. Returns masked card or None."""
    line("-")
    print(f"  PAYMENT  |  Amount due: Rs.{amount}")
    line("-")
    print("  Payment method: CARD")
    for attempt in range(3):
        card = prompt("  Enter 12-digit card number: ")
        if len(card) == 12 and card.isdigit():
            masked = "********" + card[-4:]
            print(f"  Payment of Rs.{amount} successful on card {masked}.")
            return masked
        print(f"  Invalid card. Must be exactly 12 digits. "
              f"({2 - attempt} attempt(s) left)")
    print("  Payment failed. Booking cancelled.")
    return None


# ---------------------------------------------------------------------------
# Booking
# ---------------------------------------------------------------------------
def book_ticket(username):
    view_movies()
    mid = prompt("\nEnter Movie ID to book: ")
    if not mid.isdigit() or int(mid) not in movies:
        print("Invalid Movie ID.")
        return
    movie = movies[int(mid)]

    print(f"\nShowtimes for '{movie['title']}': {', '.join(movie['shows'].keys())}")
    time = prompt("Enter showtime: ")
    if time not in movie["shows"]:
        print("Invalid showtime.")
        return

    seats = movie["shows"][time]
    show_seat_map(seats)

    raw = prompt("\nEnter seat number(s) (comma-separated, e.g. 4,5): ")
    chosen = []
    for part in raw.split(","):
        part = part.strip()
        if not part.isdigit():
            print(f"'{part}' is not a valid seat number.")
            return
        num = int(part)
        if num not in seats:
            print(f"Seat {num} does not exist for this show.")
            return
        if seats[num] is not None:
            print(f"Seat {num} is already booked.")
            return
        if num in chosen:
            print(f"Seat {num} entered twice.")
            return
        chosen.append(num)

    if not chosen:
        print("No seats selected.")
        return

    amount = movie["price"] * len(chosen)
    print(f"\nBooking {len(chosen)} seat(s) {chosen} for '{movie['title']}' at {time}.")

    masked_card = process_payment(amount)
    if masked_card is None:
        return

    # Reserve seats and store the booking
    for num in chosen:
        seats[num] = username
    bid = new_booking_id()
    bookings[bid] = {
        "booking_id": bid,
        "username": username,
        "movie_id": int(mid),
        "title": movie["title"],
        "time": time,
        "seats": chosen,
        "amount": amount,
        "card": masked_card,
    }

    line("=")
    print("              BOOKING CONFIRMED")
    line("=")
    print(f"  Booking ID : {bid}")
    print(f"  Movie      : {movie['title']} (ID {mid})")
    print(f"  Showtime   : {time}")
    print(f"  Seats      : {chosen}")
    print(f"  Amount     : Rs.{amount}  (paid via card {masked_card})")
    line("=")


def my_bookings(username):
    line("=")
    print("                 MY BOOKINGS")
    line("=")
    mine = [b for b in bookings.values() if b["username"] == username]
    if not mine:
        print("You have no bookings yet.")
        return
    for b in mine:
        print(f"  {b['booking_id']} | {b['title']} | {b['time']} | "
              f"seats {b['seats']} | Rs.{b['amount']} | card {b['card']}")
    line()


def cancel_booking(username, is_admin=False):
    line("=")
    print("                CANCEL BOOKING")
    line("=")
    bid = prompt("Enter Booking ID to cancel: ")
    booking = bookings.get(bid)
    if not booking:
        print("No booking found with that ID.")
        return
    if booking["username"] != username and not is_admin:
        print("You can only cancel your own bookings.")
        return

    # Free the seats
    movie = movies.get(booking["movie_id"])
    if movie and booking["time"] in movie["shows"]:
        for num in booking["seats"]:
            if num in movie["shows"][booking["time"]]:
                movie["shows"][booking["time"]][num] = None

    del bookings[bid]
    print(f"\nBooking {bid} cancelled. Seats {booking['seats']} are now available again.")
    print(f"(A refund of Rs.{booking['amount']} will be processed to card {booking['card']}.)")


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------
def add_movie():
    line("=")
    print("                  ADD MOVIE")
    line("=")
    title = prompt("Title: ")
    if not title:
        print("Title cannot be empty.")
        return
    genre = prompt("Genre: ") or "Unknown"

    rating_in = prompt("Rating (0-10): ")
    try:
        rating = float(rating_in)
    except ValueError:
        print("Invalid rating.")
        return

    price_in = prompt("Ticket price (Rs.): ")
    if not price_in.isdigit():
        print("Invalid price.")
        return
    price = int(price_in)

    times_in = prompt("Showtimes (comma-separated, e.g. 10:00,14:00): ")
    times = [t.strip() for t in times_in.split(",") if t.strip()]
    if not times:
        print("Need at least one showtime.")
        return

    seats_in = prompt("Seats per show: ")
    if not seats_in.isdigit() or int(seats_in) <= 0:
        print("Invalid seat count.")
        return
    seat_count = int(seats_in)

    mid = _next_movie_id[0]
    _next_movie_id[0] += 1
    movies[mid] = {
        "title": title, "genre": genre, "rating": rating, "price": price,
        "shows": {t: make_seats(seat_count) for t in times},
    }
    print(f"\nMovie '{title}' added with Movie ID {mid}.")


def add_seats():
    line("=")
    print("                  ADD SEATS")
    line("=")
    view_movies()
    mid = prompt("\nEnter Movie ID: ")
    if not mid.isdigit() or int(mid) not in movies:
        print("Invalid Movie ID.")
        return
    movie = movies[int(mid)]
    print(f"Showtimes: {', '.join(movie['shows'].keys())}")
    time = prompt("Enter showtime: ")
    if time not in movie["shows"]:
        print("Invalid showtime.")
        return
    n_in = prompt("How many seats to add? ")
    if not n_in.isdigit() or int(n_in) <= 0:
        print("Invalid number.")
        return

    seats = movie["shows"][time]
    start = max(seats.keys()) if seats else 0
    for i in range(start + 1, start + 1 + int(n_in)):
        seats[i] = None
    print(f"\nAdded {n_in} seats. '{movie['title']}' at {time} now has {len(seats)} seats.")


def view_all_bookings():
    line("=")
    print("               ALL BOOKINGS (ADMIN)")
    line("=")
    if not bookings:
        print("No bookings in the system.")
        return
    for b in bookings.values():
        print(f"  {b['booking_id']} | {b['username']} | {b['title']} | {b['time']} | "
              f"seats {b['seats']} | Rs.{b['amount']}")
    line()


# ---------------------------------------------------------------------------
# Menus
# ---------------------------------------------------------------------------
def user_menu(username):
    while True:
        line("=")
        print(f"   MAIN MENU  (user: {username})")
        line("=")
        print("  1. View movies")
        print("  2. View available seats")
        print("  3. Book ticket")
        print("  4. My bookings")
        print("  5. Cancel booking")
        print("  6. Logout")
        choice = prompt("Select an option: ")

        if choice == "1":
            view_movies()
        elif choice == "2":
            view_available_seats()
        elif choice == "3":
            book_ticket(username)
        elif choice == "4":
            my_bookings(username)
        elif choice == "5":
            cancel_booking(username)
        elif choice == "6":
            print(f"\nLogged out. Bye, {username}!")
            return
        else:
            print("Invalid option.")
        pause()


def admin_menu(username):
    while True:
        line("=")
        print(f"   ADMIN MENU  (user: {username})")
        line("=")
        print("  1. View movies")
        print("  2. Add movie")
        print("  3. Add seats")
        print("  4. View available seats")
        print("  5. View all bookings")
        print("  6. Cancel any booking")
        print("  7. Logout")
        choice = prompt("Select an option: ")

        if choice == "1":
            view_movies()
        elif choice == "2":
            add_movie()
        elif choice == "3":
            add_seats()
        elif choice == "4":
            view_available_seats()
        elif choice == "5":
            view_all_bookings()
        elif choice == "6":
            cancel_booking(username, is_admin=True)
        elif choice == "7":
            print(f"\nLogged out. Bye, {username}!")
            return
        else:
            print("Invalid option.")
        pause()


def main():
    print("\n" + "=" * 60)
    print("            WELCOME TO THE MOVIE TICKET BOOKING SYSTEM")
    print("=" * 60)
    while True:
        line("=")
        print("   START MENU")
        line("=")
        print("  1. Login")
        print("  2. Register")
        print("  3. Exit")
        choice = prompt("Select an option: ")

        if choice == "1":
            username, is_admin = login()
            if username:
                (admin_menu if is_admin else user_menu)(username)
        elif choice == "2":
            register()
        elif choice == "3":
            print("\nThank you for using the Movie Ticket Booking System. Goodbye!")
            return
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()