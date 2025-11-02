import sqlite3
from tabulate import tabulate
from datetime import datetime

# =====================================================
# DATABASE SETUP
# =====================================================

def create_db():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    # Admin Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Admin (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Book Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Book (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)

    # Member Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Member (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)

    # Issue / Return Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS IssueReturn (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER,
            book_id INTEGER,
            issue_date TEXT,
            return_date TEXT,
            fine REAL DEFAULT 0,
            FOREIGN KEY(member_id) REFERENCES Member(member_id),
            FOREIGN KEY(book_id) REFERENCES Book(book_id)
        )
    """)

    # Default admin
    cursor.execute("SELECT * FROM Admin WHERE username='admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO Admin (username, password) VALUES ('admin', 'lib123')")

    conn.commit()
    conn.close()
    print("Database initialized successfully!")


# =====================================================
# ADMIN FUNCTIONS
# =====================================================

def add_book(title, author, quantity):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO Book (title, author, quantity) VALUES (?, ?, ?)", (title, author, quantity))
    conn.commit()
    conn.close()
    print("Book added successfully!")

def update_book(book_id, title, author, quantity):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE Book SET title=?, author=?, quantity=? WHERE book_id=?", (title, author, quantity, book_id))
    conn.commit()
    conn.close()
    print("Book updated successfully!")

def view_books():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Book")
    rows = cursor.fetchall()
    conn.close()
    print(tabulate(rows, headers=["Book ID", "Title", "Author", "Quantity"], tablefmt="fancy_grid"))

def add_member(name, email):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO Member (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        print("Member added successfully!")
    except sqlite3.IntegrityError:
        print("Email already exists!")
    conn.close()

def view_members():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Member")
    rows = cursor.fetchall()
    conn.close()
    print(tabulate(rows, headers=["Member ID", "Name", "Email"], tablefmt="fancy_grid"))

def issue_book(member_id, book_id):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT quantity FROM Book WHERE book_id = ?", (book_id,))
    result = cursor.fetchone()
    if not result or result[0] <= 0:
        print("Book not available!")
        conn.close()
        return
    issue_date = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("""
        INSERT INTO IssueReturn (member_id, book_id, issue_date)
        VALUES (?, ?, ?)
    """, (member_id, book_id, issue_date))
    cursor.execute("UPDATE Book SET quantity = quantity - 1 WHERE book_id = ?", (book_id,))
    conn.commit()
    conn.close()
    print("Book issued successfully!")

def return_book(issue_id):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT issue_date, book_id FROM IssueReturn WHERE issue_id = ? AND return_date IS NULL", (issue_id,))
    result = cursor.fetchone()
    if not result:
        print("Invalid issue ID or book already returned.")
        conn.close()
        return
    issue_date, book_id = result
    issue_date_obj = datetime.strptime(issue_date, "%Y-%m-%d")
    days_held = (datetime.now() - issue_date_obj).days
    fine = max(0, (days_held - 7) * 10)
    return_date = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("""
        UPDATE IssueReturn
        SET return_date = ?, fine = ?
        WHERE issue_id = ?
    """, (return_date, fine, issue_id))
    cursor.execute("UPDATE Book SET quantity = quantity + 1 WHERE book_id = ?", (book_id,))
    conn.commit()
    conn.close()
    print(f"Book returned successfully! Fine: ₹{fine}")

def view_fines():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.issue_id, m.name, b.title, i.issue_date, i.return_date, i.fine
        FROM IssueReturn i
        JOIN Member m ON i.member_id = m.member_id
        JOIN Book b ON i.book_id = b.book_id
    """)
    rows = cursor.fetchall()
    conn.close()
    print(tabulate(rows, headers=["Issue ID", "Member", "Book", "Issue Date", "Return Date", "Fine"], tablefmt="fancy_grid"))


# =====================================================
# MEMBER FUNCTIONS
# =====================================================

def search_books(keyword):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM Book
        WHERE title LIKE ? OR author LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%"))
    rows = cursor.fetchall()
    conn.close()
    print(tabulate(rows, headers=["Book ID", "Title", "Author", "Quantity"], tablefmt="fancy_grid"))

def view_issued_books(member_id):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.issue_id, b.title, i.issue_date, i.return_date, i.fine
        FROM IssueReturn i
        JOIN Book b ON i.book_id = b.book_id
        WHERE i.member_id = ?
    """, (member_id,))
    rows = cursor.fetchall()
    conn.close()
    print(tabulate(rows, headers=["Issue ID", "Book Title", "Issue Date", "Return Date", "Fine"], tablefmt="fancy_grid"))


# =====================================================
# MENUS
# =====================================================

def admin_menu():
    while True:
        print("\n=====LIBRARIAN MENU =====")
        print("1. Add Book")
        print("2. Update Book")
        print("3. View Books")
        print("4. Add Member")
        print("5. View Members")
        print("6. Issue Book")
        print("7. Return Book")
        print("8. View Fine Reports")
        print("9. Logout")
        choice = input("Enter choice: ")

        if choice == "1":
            title = input("Title: ")
            author = input("Author: ")
            quantity = int(input("Quantity: "))
            add_book(title, author, quantity)
        elif choice == "2":
            book_id = int(input("Book ID: "))
            title = input("New Title: ")
            author = input("New Author: ")
            quantity = int(input("New Quantity: "))
            update_book(book_id, title, author, quantity)
        elif choice == "3":
            view_books()
        elif choice == "4":
            name = input("Member Name: ")
            email = input("Member Email: ")
            add_member(name, email)
        elif choice == "5":
            view_members()
        elif choice == "6":
            member_id = int(input("Member ID: "))
            book_id = int(input("Book ID: "))
            issue_book(member_id, book_id)
        elif choice == "7":
            issue_id = int(input("Issue ID: "))
            return_book(issue_id)
        elif choice == "8":
            view_fines()
        elif choice == "9":
            print("Logging out...")
            break
        else:
            print("Invalid choice!")

def member_menu(member_id):
    while True:
        print("\n=====MEMBER MENU =====")
        print("1. Search Books")
        print("2. View Issued Books")
        print("3. Logout")
        choice = input("Enter choice: ")

        if choice == "1":
            keyword = input("Enter book title/author to search: ")
            search_books(keyword)
        elif choice == "2":
            view_issued_books(member_id)
        elif choice == "3":
            print("Logging out...")
            break
        else:
            print("Invalid choice!")


# =====================================================
# LOGIN SYSTEM
# =====================================================

def login():
    create_db()
    print("\n========== LOGIN ==========\n")
    role = input("Login as (admin/member): ").strip().lower()

    if role == "admin":
        username = input("Username: ")
        password = input("Password: ")
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Admin WHERE username = ? AND password = ?", (username, password))
        admin = cursor.fetchone()
        conn.close()
        if admin:
            print("\nLogin successful! Welcome Librarian.")
            admin_menu()
        else:
            print("Invalid credentials!")

    elif role == "member":
        member_id = int(input("Enter your Member ID: "))
        print("\nWelcome Member!")
        member_menu(member_id)
    else:
        print("Invalid role.")


# =====================================================
# MAIN
# =====================================================
if __name__ == "__main__":
    login()
