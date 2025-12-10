from db import init_db
from services import (
    create_customer,
    create_account,
    deposit,
    withdraw,
    transfer,
    get_balance,
    get_account_by_number,
    get_transactions,
)


def read_int(prompt: str) -> int:
    while True:
        value = input(prompt).strip()
        try:
            return int(value)
        except ValueError:
            print("Please enter a valid integer.")


def read_float(prompt: str) -> float:
    while True:
        value = input(prompt).strip()
        try:
            return float(value)
        except ValueError:
            print("Please enter a valid number.")


def print_menu():
    print("\n========== Banking Management System ==========")
    print("1. Create New Customer")
    print("2. Open New Account for Existing Customer")
    print("3. Deposit")
    print("4. Withdraw")
    print("5. Transfer")
    print("6. Check Account Balance")
    print("7. View Last 10 Transactions")
    print("0. Exit")
    print("===============================================")


def handle_create_customer():
    print("\n--- Create New Customer ---")
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()
    address = input("Address: ").strip()

    try:
        customer_id = create_customer(name, email, phone, address)
        print(f"Customer created successfully with ID: {customer_id}")
    except ValueError as e:
        print(f"Error: {e}")


def handle_open_account():
    print("\n--- Open New Account ---")
    customer_id = read_int("Existing Customer ID: ")
    account_number = input("New Account Number (must be unique): ").strip()
    initial_deposit = read_float("Initial Deposit: ")

    try:
        account_id = create_account(customer_id, account_number, initial_deposit)
        print(f"Account created successfully with ID: {account_id}")
    except ValueError as e:
        print(f"Error: {e}")


def handle_deposit():
    print("\n--- Deposit ---")
    account_number = input("Account Number: ").strip()
    amount = read_float("Amount to deposit: ")

    try:
        deposit(account_number, amount)
        print("Deposit successful.")
    except ValueError as e:
        print(f"Error: {e}")


def handle_withdraw():
    print("\n--- Withdraw ---")
    account_number = input("Account Number: ").strip()
    amount = read_float("Amount to withdraw: ")

    try:
        withdraw(account_number, amount)
        print("Withdrawal successful.")
    except ValueError as e:
        print(f"Error: {e}")


def handle_transfer():
    print("\n--- Transfer ---")
    from_account = input("From Account Number: ").strip()
    to_account = input("To Account Number: ").strip()
    amount = read_float("Amount to transfer: ")

    try:
        transfer(from_account, to_account, amount)
        print("Transfer successful.")
    except ValueError as e:
        print(f"Error: {e}")


def handle_check_balance():
    print("\n--- Check Account Balance ---")
    account_number = input("Account Number: ").strip()

    try:
        balance = get_balance(account_number)
        acc = get_account_by_number(account_number)
        status = acc.status if acc else "UNKNOWN"
        print(f"Account: {account_number}")
        print(f"Status: {status}")
        print(f"Balance: {balance:.2f}")
    except ValueError as e:
        print(f"Error: {e}")


def handle_view_transactions():
    print("\n--- View Last 10 Transactions ---")
    account_number = input("Account Number: ").strip()

    try:
        rows = get_transactions(account_number, limit=10)
        if not rows:
            print("No transactions found.")
            return

        print(f"\nLast {len(rows)} transaction(s) for account {account_number}:")
        print("-" * 70)
        print(f"{'ID':<5} {'Type':<12} {'Amount':<10} {'Date':<20} {'Desc':<20}")
        print("-" * 70)
        for row in rows:
            print(
                f"{row['id']:<5} "
                f"{row['type']:<12} "
                f"{row['amount']:<10.2f} "
                f"{row['created_at']:<20} "
                f"{(row['description'] or '')[:20]:<20}"
            )
        print("-" * 70)

    except ValueError as e:
        print(f"Error: {e}")


def main():
    
    init_db()
    print("Welcome to the Banking Management System!")

    while True:
        print_menu()
        choice = input("Choose an option (0-7): ").strip()

        if choice == "1":
            handle_create_customer()
        elif choice == "2":
            handle_open_account()
        elif choice == "3":
            handle_deposit()
        elif choice == "4":
            handle_withdraw()
        elif choice == "5":
            handle_transfer()
        elif choice == "6":
            handle_check_balance()
        elif choice == "7":
            handle_view_transactions()
        elif choice == "0":
            print("Exiting... Goodbye!")
            break
        else:
            print("Invalid option. Please choose between 0 and 7.")


if __name__ == "__main__":
    main()