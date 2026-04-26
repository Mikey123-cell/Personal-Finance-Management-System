import sys
import re
from db_connection import test_connection
from finance_tracker import (
    add_income, view_income, delete_income,
    add_expense, view_expenses, delete_expense,
    view_categories, view_balance,
    monthly_summary, view_all_summary
)
from reports import (
    chart_spending_by_category,
    chart_monthly_comparison,
    chart_balance_all_users
)


def ask_int(prompt):
    while True:
        try:
            return int(input(f"  {prompt}"))
        except ValueError:
            print("  Please enter a valid whole number.")


def ask_float(prompt):
    while True:
        try:
            val = float(input(f"  {prompt}").replace(',', ''))
            if val <= 0:
                print("  Amount must be greater than 0.")
            else:
                return val
        except ValueError:
            print("  Please enter a valid number.")


def ask_date():
    while True:
        d = input("  Date (YYYY-MM-DD): ").strip()
        if re.match(r'^\d{4}-\d{2}-\d{2}$', d):
            return d
        print("  Wrong format. Example: 2024-01-15")


def show_menu(user_id):
    print("\n" + "=" * 50)
    print("   Personal Finance Management System")
    print(f"   User ID: {user_id}")
    print("=" * 50)
    print("  [1] View income")
    print("  [2] Add income")
    print("  [3] Delete income")
    print("  [4] View expenses")
    print("  [5] Add expense")
    print("  [6] Delete expense")
    print("  [7] View bank balance")
    print("  [8] Monthly report")
    print("  [9] All users summary")
    print("  [A] Chart: spending by category")
    print("  [B] Chart: monthly income vs expense")
    print("  [C] Chart: balance all users")
    print("  [0] Exit")
    print("=" * 50)


def main():
    print("\n  Personal Finance Management System")
    print("  Connecting to database...")

    if not test_connection():
        print("  Failed to connect. Check db_config.py and try again.")
        sys.exit(1)

    print("\n  Available users: 1=Nguyen Van An  2=Tran Thi Bich  3=Le Quoc Cuong")
    print("                   4=Pham Thu Dung  5=Hoang Minh Em")
    user_id = ask_int("Enter your User ID: ")

    while True:
        show_menu(user_id)
        choice = input("  Choose an option: ").strip().upper()

        if choice == '1':
            view_income(user_id)

        elif choice == '2':
            print("\n  -- Add Income --")
            amount = ask_float("Amount (VND): ")
            date   = ask_date()
            desc   = input("  Description: ").strip()
            add_income(user_id, amount, date, desc)

        elif choice == '3':
            view_income(user_id)
            iid = ask_int("Enter Income ID to delete (0 to cancel): ")
            if iid != 0:
                confirm = input(f"  Delete income #{iid}? (y/n): ").strip().lower()
                if confirm == 'y':
                    delete_income(iid)

        elif choice == '4':
            view_expenses(user_id)

        elif choice == '5':
            print("\n  -- Add Expense --")
            view_categories()
            cat_id = ask_int("Category ID: ")
            amount = ask_float("Amount (VND): ")
            date   = ask_date()
            desc   = input("  Description: ").strip()
            add_expense(user_id, cat_id, amount, date, desc)

        elif choice == '6':
            view_expenses(user_id)
            eid = ask_int("Enter Expense ID to delete (0 to cancel): ")
            if eid != 0:
                confirm = input(f"  Delete expense #{eid}? (y/n): ").strip().lower()
                if confirm == 'y':
                    delete_expense(eid)

        elif choice == '7':
            view_balance(user_id)

        elif choice == '8':
            year  = ask_int("Year (e.g. 2024): ")
            month = ask_int("Month (1-12): ")
            monthly_summary(user_id, year, month)

        elif choice == '9':
            view_all_summary()

        elif choice == 'A':
            chart_spending_by_category(user_id)

        elif choice == 'B':
            chart_monthly_comparison(user_id)

        elif choice == 'C':
            chart_balance_all_users()

        elif choice == '0':
            print("\n  Goodbye!\n")
            sys.exit(0)

        else:
            print("  Invalid option. Please try again.")

        input("\n  [Press Enter to continue...]")


if __name__ == '__main__':
    main()
