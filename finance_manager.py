import sqlite3

DB_NAME = "fintrack.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def setup_database():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            yearly_income REAL NOT NULL,
            yearly_savings REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            description TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


def read_float(prompt):
    while True:
        try:
            value = float(input(prompt).strip())
            if value < 0:
                print("Please enter a non-negative number.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number (example: 12.50).")


def read_int(prompt):
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Please enter a valid integer (example: 1).")


def create_user(name, yearly_income, yearly_savings):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (name, yearly_income, yearly_savings) VALUES (?, ?, ?)",
        (name, yearly_income, yearly_savings)
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return user_id


def list_users():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM users ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_user(user_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, yearly_income, yearly_savings FROM users WHERE id = ?",
        (user_id,)
    )
    user = cursor.fetchone()
    conn.close()
    return user


def add_expense(user_id, amount, description):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO expenses (user_id, amount, description) VALUES (?, ?, ?)",
        (user_id, amount, description)
    )
    conn.commit()
    conn.close()


def get_expenses(user_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT amount, description, created_at FROM expenses WHERE user_id = ? ORDER BY id",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_total_expenses(user_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = ?",
        (user_id,)
    )
    total = cursor.fetchone()[0]
    conn.close()
    return float(total)


def show_year_summary(user_id):
    user = get_user(user_id)
    if not user:
        print("User not found.")
        return

    _, name, yearly_income, yearly_savings = user
    total_expenses = get_total_expenses(user_id)
    remaining_income = yearly_income - total_expenses

    print("\n==============================")
    print(f"User: {name} (ID {user_id})")
    print(f"Total Income (Year): ${yearly_income:.2f}")
    print(f"Total Savings (Year): ${yearly_savings:.2f}")
    print(f"Total Expenses (Year): ${total_expenses:.2f}")
    print(f"Remaining Income (Year): ${remaining_income:.2f}")
    print("==============================\n")

    expenses = get_expenses(user_id)
    if not expenses:
        print("No expenses recorded yet.\n")
        return

    print("Expenses:")
    for amount, description, created_at in expenses:
        print(f"- ${amount:.2f} | {description} | {created_at}")
    print()


def main():
    setup_database()
    print("\n=== FinTrack (Yearly) ===")

    while True:
        print("\nMenu:")
        print("1) Create new user (yearly income/savings)")
        print("2) List users")
        print("3) Add expense (amount + what it was for)")
        print("4) View yearly summary + list all expenses")
        print("5) Exit")

        choice = input("Choose (1-5): ").strip()

        if choice == "1":
            name = input("Name: ").strip()
            if not name:
                print("Name cannot be empty.")
                continue

            yearly_income = read_float("Yearly income: ")
            yearly_savings = read_float("Yearly savings: ")

            user_id = create_user(name, yearly_income, yearly_savings)
            print(f"✅ Created user '{name}' with ID {user_id}")

        elif choice == "2":
            users = list_users()
            if not users:
                print("No users yet.")
            else:
                print("\nUsers:")
                for uid, name in users:
                    print(f"- ID {uid}: {name}")

        elif choice == "3":
            user_id = read_int("User ID: ")
            user = get_user(user_id)
            if not user:
                print("User not found.")
                continue

            amount = read_float("Expense amount: ")
            description = input("What was it for? ").strip()
            if not description:
                print("Description cannot be empty.")
                continue

            add_expense(user_id, amount, description)
            print(f"✅ Saved expense ${amount:.2f} for '{description}'")

        elif choice == "4":
            user_id = read_int("User ID: ")
            show_year_summary(user_id)

        elif choice == "5":
            print("Bye!")
            break
        else:
            print("Please choose 1-5.")


if __name__ == "__main__":
    main()
