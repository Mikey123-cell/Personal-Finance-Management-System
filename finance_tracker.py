from db_connection import get_connection
from tabulate import tabulate


# ── INCOME ─────────────────────────────────────────────────────────────

def add_income(user_id, amount, date, description):
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO Income (UserID, Amount, IncomeDate, Description) VALUES (%s, %s, %s, %s)",
            (user_id, amount, date, description)
        )
        conn.commit()
        # Note: trg_income_insert trigger automatically updates BankAccounts.Balance
        print(f"  Income of {float(amount):,.0f} VND added. Bank balance updated automatically.")
    except Exception as e:
        conn.rollback()
        print(f"  Error: {e}")
    finally:
        cursor.close()
        conn.close()


def view_income(user_id):
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT IncomeID, FORMAT(Amount, 0), IncomeDate, IFNULL(Description, '-') "
            "FROM Income WHERE UserID = %s ORDER BY IncomeDate DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        if rows:
            print("\n  Income Records:")
            print(tabulate(rows, headers=["ID", "Amount (VND)", "Date", "Description"], tablefmt="grid"))
        else:
            print("  No income records found.")
    finally:
        cursor.close()
        conn.close()


def delete_income(income_id):
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM Income WHERE IncomeID = %s", (income_id,))
        if cursor.rowcount > 0:
            conn.commit()
            print(f"  Income #{income_id} deleted. Balance reversed automatically by trigger.")
        else:
            print("  Record not found.")
    except Exception as e:
        conn.rollback()
        print(f"  Error: {e}")
    finally:
        cursor.close()
        conn.close()


# ── EXPENSES ────────────────────────────────────────────────────────────

def view_categories():
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT CategoryID, CategoryName FROM ExpenseCategories ORDER BY CategoryID")
        rows = cursor.fetchall()
        print("\n  Expense Categories:")
        for r in rows:
            print(f"    [{r[0]}] {r[1]}")
    finally:
        cursor.close()
        conn.close()


def add_expense(user_id, category_id, amount, date, description):
    """
    Calls stored procedure sp_add_expense which checks balance first.
    Uses two separate connections to safely retrieve the OUT parameter.
    """
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        # Call SP and get result via OUT parameter using session variable
        cursor.execute(
            "CALL sp_add_expense(%s, %s, %s, %s, %s, @res)",
            (user_id, category_id, amount, date, description)
        )
        conn.commit()
        # Fetch the OUT parameter value
        cursor.execute("SELECT @res")
        row = cursor.fetchone()
        print(f"  {row[0] if row and row[0] else 'Done.'}")
    except Exception as e:
        conn.rollback()
        print(f"  Error: {e}")
    finally:
        cursor.close()
        conn.close()


def view_expenses(user_id):
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT ex.ExpenseID, ec.CategoryName, FORMAT(ex.Amount, 0), "
            "       ex.ExpenseDate, IFNULL(ex.Description, '-') "
            "FROM Expenses ex "
            "JOIN ExpenseCategories ec ON ex.CategoryID = ec.CategoryID "
            "WHERE ex.UserID = %s ORDER BY ex.ExpenseDate DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        if rows:
            print("\n  Expense Records:")
            print(tabulate(rows, headers=["ID", "Category", "Amount (VND)", "Date", "Description"], tablefmt="grid"))
        else:
            print("  No expense records found.")
    finally:
        cursor.close()
        conn.close()


def delete_expense(expense_id):
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM Expenses WHERE ExpenseID = %s", (expense_id,))
        if cursor.rowcount > 0:
            conn.commit()
            print(f"  Expense #{expense_id} deleted. Balance restored automatically by trigger.")
        else:
            print("  Record not found.")
    except Exception as e:
        conn.rollback()
        print(f"  Error: {e}")
    finally:
        cursor.close()
        conn.close()


# ── BANK ACCOUNT ────────────────────────────────────────────────────────

def view_balance(user_id):
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT BankName, FORMAT(Balance, 0) FROM BankAccounts WHERE UserID = %s",
            (user_id,)
        )
        rows = cursor.fetchall()
        if rows:
            print("\n  Bank Account:")
            print(tabulate(rows, headers=["Bank", "Balance (VND)"], tablefmt="grid"))
        else:
            print("  No bank account found.")
    finally:
        cursor.close()
        conn.close()


# ── REPORTS ─────────────────────────────────────────────────────────────

def monthly_summary(user_id, year, month):
    """
    Calls sp_monthly_report which internally uses the three UDFs:
    fn_get_total_income, fn_get_total_expense, fn_budget_status.
    Uses separate queries to avoid nextset() compatibility issues.
    """
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        print(f"\n  === Monthly Report: {month}/{year} ===")

        # Part 1: Call UDFs directly for overview (more reliable than nextset)
        cursor.execute(
            "SELECT fn_get_total_income(%s,%s,%s), fn_get_total_expense(%s,%s,%s), fn_budget_status(%s,%s,%s)",
            (user_id, year, month, user_id, year, month, user_id, year, month)
        )
        row = cursor.fetchone()
        if row:
            overview = [["Total Income", "Total Expense", "Budget Status"],
                        [f"{float(row[0]):,.0f} VND", f"{float(row[1]):,.0f} VND", row[2]]]
            print(tabulate([overview[1]], headers=overview[0], tablefmt="grid"))

        # Part 2: Category breakdown
        cursor.execute(
            "SELECT ec.CategoryName, FORMAT(SUM(ex.Amount), 0), COUNT(*) "
            "FROM Expenses ex "
            "JOIN ExpenseCategories ec ON ex.CategoryID = ec.CategoryID "
            "WHERE ex.UserID = %s AND YEAR(ex.ExpenseDate) = %s AND MONTH(ex.ExpenseDate) = %s "
            "GROUP BY ec.CategoryName ORDER BY SUM(ex.Amount) DESC",
            (user_id, year, month)
        )
        details = cursor.fetchall()
        if details:
            print("\n  Spending by Category:")
            print(tabulate(details, headers=["Category", "Amount (VND)", "Transactions"], tablefmt="grid"))
        else:
            print("  No expense data for this month.")
    except Exception as e:
        print(f"  Error: {e}")
    finally:
        cursor.close()
        conn.close()


def view_all_summary():
    """Shows monthly summary for all users using the vw_monthly_summary view."""
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT UserName, "
            "       CONCAT(ReportMonth, '/', ReportYear), "
            "       FORMAT(TotalIncome, 0), "
            "       FORMAT(TotalExpense, 0), "
            "       FORMAT(TotalIncome - TotalExpense, 0) "
            "FROM vw_monthly_summary "
            "ORDER BY UserID, ReportYear, ReportMonth"
        )
        rows = cursor.fetchall()
        if rows:
            print("\n  All Users - Monthly Summary:")
            print(tabulate(rows, headers=["User", "Month/Year", "Income", "Expense", "Net Balance"], tablefmt="grid"))
        else:
            print("  No data found.")
    finally:
        cursor.close()
        conn.close()
