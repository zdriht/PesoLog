import json
import os
import sys
from datetime import datetime

# Ensure the Philippine Peso symbol (₱) prints properly on Windows terminals
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Locate expenses.json in the same folder as main.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "expenses.json")

CATEGORIES = [
    "Food",
    "Transportation",
    "School",
    "Bills",
    "Entertainment",
    "Others",
]


def load_expenses():
    # Load expense records from expenses.json, or create the file if missing.
    if not os.path.exists(FILE_NAME):
        save_expenses([])
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            data = json.load(file)
            if "expenses" in data and isinstance(data["expenses"], list):
                return data["expenses"]
            return []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        print("\n[Notice] Could not read expenses.json. Starting with an empty list.")
        return []


def save_expenses(expenses):
    # Save all expense records to expenses.json.
    data = {"expenses": expenses}
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
    except OSError:
        print("\n[Error] Failed to save records to expenses.json.")


def generate_id(expenses):
    # Generate the next unique expense ID.
    highest_id = 0
    for expense in expenses:
        if expense["id"] > highest_id:
            highest_id = expense["id"]
    return highest_id + 1


def find_expense_by_id(expenses, expense_id):
    # Find and return an expense dictionary matching the given ID, or None.
    for expense in expenses:
        if expense["id"] == expense_id:
            return expense
    return None


def get_valid_amount(prompt, allow_blank=False):
    # Ask the user for a positive numeric amount.
    while True:
        user_input = input(prompt).strip()

        if allow_blank and user_input == "":
            return None

        try:
            amount = float(user_input)
            if not (amount > 0):
                print("Amount must be greater than zero. Please try again.")
                continue
            return round(amount, 2)
        except ValueError:
            print("Invalid amount. Please enter numbers only (example: 150 or 75.50).")


def get_valid_date(prompt, allow_blank=False):
    # Ask the user for a valid date in YYYY-MM-DD format.
    while True:
        date_input = input(prompt).strip()

        if allow_blank and date_input == "":
            return None

        if len(date_input) != 10:
            print("Invalid date format. Please use YYYY-MM-DD (example: 2026-12-10).")
            continue

        try:
            datetime.strptime(date_input, "%Y-%m-%d")
            return date_input
        except ValueError:
            print("Invalid date. Please enter a real date in YYYY-MM-DD format.")


def get_valid_category(allow_blank=False):
    # Let the user choose a category number or type a custom category name.
    print("\nSelect a category:")
    for index in range(len(CATEGORIES)):
        print(f"  [{index + 1}] {CATEGORIES[index]}")

    while True:
        choice = input("Enter category number or type a custom category: ").strip()

        if allow_blank and choice == "":
            return None

        if choice.isdigit():
            number = int(choice)
            if 1 <= number <= len(CATEGORIES):
                return CATEGORIES[number - 1]
            print(
                f"Please choose a number from 1 to {len(CATEGORIES)}, or type a name."
            )
        elif choice != "":
            return choice
        else:
            print("Category cannot be empty. Please try again.")


def get_valid_description(prompt, allow_blank=False):
    # Ask the user for a short expense description.
    while True:
        description = input(prompt).strip()

        if allow_blank and description == "":
            return None

        if description != "":
            return description

        print("Description cannot be empty. Please try again.")


def calculate_total(expenses):
    # Calculate and return the total amount of all recorded expenses.
    total = 0.0
    for expense in expenses:
        total += expense["amount"]
    return round(total, 2)


def display_expenses_table(expenses):
    # Display a list of expense dictionaries in an organized table.
    if len(expenses) == 0:
        print("\nNo expense records found.")
        return

    print("\n" + "=" * 75)
    print(f"{'ID':<5} {'Date':<12} {'Category':<16} {'Amount':>12}   {'Description'}")
    print("-" * 75)

    for expense in expenses:
        amount_text = f"₱{expense['amount']:,.2f}"
        print(
            f"{expense['id']:<5} "
            f"{expense['date']:<12} "
            f"{expense['category']:<16} "
            f"{amount_text:>12}   "
            f"{expense['description']}"
        )

    print("=" * 75)


def add_expense(expenses):
    # Add a new expense record and save it to JSON.
    print("\n--- ADD EXPENSE ---")
    amount = get_valid_amount("Enter amount (₱): ")
    category = get_valid_category()
    date = get_valid_date("Enter date (YYYY-MM-DD): ")
    description = get_valid_description("Enter description: ")

    new_expense = {
        "id": generate_id(expenses),
        "amount": amount,
        "category": category,
        "date": date,
        "description": description,
    }

    expenses.append(new_expense)
    save_expenses(expenses)

    total = calculate_total(expenses)
    print(f"\nExpense added successfully! (ID: {new_expense['id']})")
    print(f"Updated Total Spending: ₱{total:,.2f}")


def view_expenses(expenses):
    # Display all recorded expenses.
    print("\n--- ALL RECORDED EXPENSES ---")
    display_expenses_table(expenses)


def edit_expense(expenses):
    # Search an expense by ID and update its fields.
    print("\n--- EDIT EXPENSE ---")
    if len(expenses) == 0:
        print("No expenses available to edit.")
        return

    display_expenses_table(expenses)

    try:
        expense_id = int(input("\nEnter the ID of the expense to edit: ").strip())
    except ValueError:
        print("Invalid ID. Please enter a valid number.")
        return

    expense = find_expense_by_id(expenses, expense_id)
    if expense is None:
        print(f"Expense with ID {expense_id} was not found.")
        return

    print("\nPress Enter to keep the current value.")
    new_amount = get_valid_amount(
        f"New amount (current: ₱{expense['amount']:,.2f}): ",
        allow_blank=True,
    )

    print(f"Current category: {expense['category']}")
    new_category = get_valid_category(allow_blank=True)

    new_date = get_valid_date(
        f"New date YYYY-MM-DD (current: {expense['date']}): ",
        allow_blank=True,
    )
    new_description = get_valid_description(
        f"New description (current: {expense['description']}): ",
        allow_blank=True,
    )

    if new_amount is not None:
        expense["amount"] = new_amount
    if new_category is not None:
        expense["category"] = new_category
    if new_date is not None:
        expense["date"] = new_date
    if new_description is not None:
        expense["description"] = new_description

    save_expenses(expenses)
    total = calculate_total(expenses)
    print(f"\nExpense ID {expense_id} updated successfully!")
    print(f"Updated Total Spending: ₱{total:,.2f}")


def delete_expense(expenses):
    # Delete an expense by ID after user confirmation.
    print("\n--- DELETE EXPENSE ---")
    if len(expenses) == 0:
        print("No expenses available to delete.")
        return

    display_expenses_table(expenses)

    try:
        expense_id = int(input("\nEnter the ID of the expense to delete: ").strip())
    except ValueError:
        print("Invalid ID. Please enter a valid number.")
        return

    expense = find_expense_by_id(expenses, expense_id)
    if expense is None:
        print(f"Expense with ID {expense_id} was not found.")
        return

    print("\nSelected Expense:")
    print(f"  ID:          {expense['id']}")
    print(f"  Amount:      ₱{expense['amount']:,.2f}")
    print(f"  Category:    {expense['category']}")
    print(f"  Date:        {expense['date']}")
    print(f"  Description: {expense['description']}")

    confirm = (
        input("\nAre you sure you want to delete this expense? (y/n): ").strip().lower()
    )
    if confirm == "y" or confirm == "yes":
        expenses.remove(expense)
        save_expenses(expenses)
        total = calculate_total(expenses)
        print(f"\nExpense ID {expense_id} deleted successfully!")
        print(f"Updated Total Spending: ₱{total:,.2f}")
    else:
        print("\nDeletion cancelled.")


def get_category_key(expense):
    # Return lowercase category name for sorting.
    return expense["category"].lower()


def get_date_key(expense):
    # Return date string for sorting.
    return expense["date"]


def get_amount_key(expense):
    # Return numeric amount for sorting.
    return expense["amount"]


def organize_expenses(expenses):
    # Sort and display expenses by category, date, or amount.
    print("\n--- ORGANIZE EXPENSES ---")
    if len(expenses) == 0:
        print("No expenses available to organize.")
        return

    print("Sort expenses by:")
    print("[1] Category (A to Z)")
    print("[2] Date (Oldest to Newest)")
    print("[3] Date (Newest to Oldest)")
    print("[4] Amount (Lowest to Highest)")
    print("[5] Amount (Highest to Lowest)")
    print("[0] Back to Main Menu")

    choice = input("\nEnter your choice: ").strip()

    if choice == "1":
        sorted_expenses = sorted(expenses, key=get_category_key)
        print("\nExpenses Organized by Category (A to Z):")
        display_expenses_table(sorted_expenses)
    elif choice == "2":
        sorted_expenses = sorted(expenses, key=get_date_key)
        print("\nExpenses Organized by Date (Oldest to Newest):")
        display_expenses_table(sorted_expenses)
    elif choice == "3":
        sorted_expenses = sorted(expenses, key=get_date_key, reverse=True)
        print("\nExpenses Organized by Date (Newest to Oldest):")
        display_expenses_table(sorted_expenses)
    elif choice == "4":
        sorted_expenses = sorted(expenses, key=get_amount_key)
        print("\nExpenses Organized by Amount (Lowest to Highest):")
        display_expenses_table(sorted_expenses)
    elif choice == "5":
        sorted_expenses = sorted(expenses, key=get_amount_key, reverse=True)
        print("\nExpenses Organized by Amount (Highest to Lowest):")
        display_expenses_table(sorted_expenses)
    elif choice == "0":
        return
    else:
        print("Invalid choice. Returning to main menu.")


def display_total_spending(expenses):
    # Display the total spending across all recorded expenses.
    total = calculate_total(expenses)
    print("\n--- TOTAL SPENDING ---")
    print(f"Total Recorded Expenses: {len(expenses)}")
    print(f"Total Spending: ₱{total:,.2f}")


def display_menu():
    # Print the main menu.
    print("\n====================================")
    print("             PESOLOG")
    print("       EXPENSE TRACKING SYSTEM")
    print("====================================")
    print()
    print("[1] Add Expense")
    print("[2] View Expenses")
    print("[3] Edit Expense")
    print("[4] Delete Expense")
    print("[5] Organize Expenses")
    print("[6] Display Total Spending")
    print("[0] Exit")
    print()
    print("====================================")


def main():
    # Run the main menu loop of PesoLog.
    expenses = load_expenses()

    while True:
        display_menu()
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            edit_expense(expenses)
        elif choice == "4":
            delete_expense(expenses)
        elif choice == "5":
            organize_expenses(expenses)
        elif choice == "6":
            display_total_spending(expenses)
        elif choice == "0":
            print("\nThank you for using PesoLog. Goodbye!")
            break
        else:
            print("\nInvalid choice. Please enter a number from 0 to 6.")


if __name__ == "__main__":
    main()
