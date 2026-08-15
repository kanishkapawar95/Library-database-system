"""
Library Management System
A menu-driven CLI application using Python + MySQL.

Features:
- Add / view / search books
- Add / view members
- Issue and return books (with automatic fine calculation)
- View currently issued books
"""

from datetime import date, timedelta
from db import get_connection

FINE_PER_DAY = 5          # fine in currency units per day late
LOAN_PERIOD_DAYS = 14     # default borrowing period


def add_book():
    title = input("Book title: ").strip()
    author = input("Author: ").strip()
    genre = input("Genre: ").strip()
    copies = int(input("Number of copies: ").strip())

    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO books (title, author, genre, total_copies, available_copies) "
        "VALUES (%s, %s, %s, %s, %s)",
        (title, author, genre, copies, copies)
    )
    conn.commit()
    print(f"'{title}' added with {copies} copies.\n")
    cursor.close()
    conn.close()


def view_books():
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute("SELECT book_id, title, author, genre, available_copies, total_copies FROM books")
    rows = cursor.fetchall()

    if not rows:
        print("No books in the library yet.\n")
    else:
        print(f"\n{'ID':<5}{'Title':<30}{'Author':<20}{'Genre':<15}{'Available':<10}{'Total':<5}")
        print("-" * 85)
        for r in rows:
            print(f"{r[0]:<5}{r[1]:<30}{r[2]:<20}{r[3]:<15}{r[4]:<10}{r[5]:<5}")
        print()
    cursor.close()
    conn.close()


def search_book():
    keyword = input("Enter title or author to search: ").strip()
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute(
        "SELECT book_id, title, author, available_copies FROM books "
        "WHERE title LIKE %s OR author LIKE %s",
        (f"%{keyword}%", f"%{keyword}%")
    )
    rows = cursor.fetchall()
    if not rows:
        print("No matching books found.\n")
    else:
        for r in rows:
            print(f"ID: {r[0]} | {r[1]} by {r[2]} | Available: {r[3]}")
        print()
    cursor.close()
    conn.close()


def add_member():
    name = input("Member name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()

    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO members (name, email, phone) VALUES (%s, %s, %s)",
            (name, email, phone)
        )
        conn.commit()
        print(f"Member '{name}' added.\n")
    except Exception as e:
        print(f"Error: {e}\n")
    cursor.close()
    conn.close()


def view_members():
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute("SELECT member_id, name, email, phone FROM members")
    rows = cursor.fetchall()
    if not rows:
        print("No members registered yet.\n")
    else:
        for r in rows:
            print(f"ID: {r[0]} | {r[1]} | {r[2]} | {r[3]}")
        print()
    cursor.close()
    conn.close()


def issue_book():
    book_id = int(input("Book ID to issue: ").strip())
    member_id = int(input("Member ID: ").strip())

    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute("SELECT available_copies FROM books WHERE book_id = %s", (book_id,))
    result = cursor.fetchone()

    if not result:
        print("Book not found.\n")
    elif result[0] <= 0:
        print("No copies available right now.\n")
    else:
        issue_date = date.today()
        due_date = issue_date + timedelta(days=LOAN_PERIOD_DAYS)
        cursor.execute(
            "INSERT INTO transactions (book_id, member_id, issue_date, due_date) "
            "VALUES (%s, %s, %s, %s)",
            (book_id, member_id, issue_date, due_date)
        )
        cursor.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s",
            (book_id,)
        )
        conn.commit()
        print(f"Book issued. Due date: {due_date}\n")

    cursor.close()
    conn.close()


def return_book():
    transaction_id = int(input("Transaction ID (see 'View Issued Books'): ").strip())

    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute(
        "SELECT book_id, due_date, return_date FROM transactions WHERE transaction_id = %s",
        (transaction_id,)
    )
    result = cursor.fetchone()

    if not result:
        print("Transaction not found.\n")
    elif result[2] is not None:
        print("This book has already been returned.\n")
    else:
        book_id, due_date, _ = result
        return_date = date.today()
        days_late = (return_date - due_date).days
        fine = max(0, days_late) * FINE_PER_DAY

        cursor.execute(
            "UPDATE transactions SET return_date = %s, fine = %s WHERE transaction_id = %s",
            (return_date, fine, transaction_id)
        )
        cursor.execute(
            "UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s",
            (book_id,)
        )
        conn.commit()

        if fine > 0:
            print(f"Book returned. Late by {days_late} day(s). Fine: {fine}\n")
        else:
            print("Book returned on time. No fine.\n")

    cursor.close()
    conn.close()


def view_issued_books():
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    cursor.execute(
        "SELECT t.transaction_id, b.title, m.name, t.issue_date, t.due_date "
        "FROM transactions t "
        "JOIN books b ON t.book_id = b.book_id "
        "JOIN members m ON t.member_id = m.member_id "
        "WHERE t.return_date IS NULL"
    )
    rows = cursor.fetchall()
    if not rows:
        print("No books currently issued.\n")
    else:
        print(f"\n{'TxnID':<8}{'Book':<25}{'Member':<20}{'Issued':<12}{'Due':<12}")
        print("-" * 77)
        for r in rows:
            print(f"{r[0]:<8}{r[1]:<25}{r[2]:<20}{str(r[3]):<12}{str(r[4]):<12}")
        print()
    cursor.close()
    conn.close()


def main_menu():
    menu = """
========== LIBRARY MANAGEMENT SYSTEM ==========
1. Add Book
2. View All Books
3. Search Book
4. Add Member
5. View Members
6. Issue Book
7. Return Book
8. View Issued Books
9. Exit
=================================================
"""
    actions = {
        "1": add_book,
        "2": view_books,
        "3": search_book,
        "4": add_member,
        "5": view_members,
        "6": issue_book,
        "7": return_book,
        "8": view_issued_books,
    }

    while True:
        print(menu)
        choice = input("Enter your choice: ").strip()
        if choice == "9":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            try:
                action()
            except Exception as e:
                print(f"Something went wrong: {e}\n")
        else:
            print("Invalid choice. Try again.\n")


if __name__ == "__main__":
    main_menu()