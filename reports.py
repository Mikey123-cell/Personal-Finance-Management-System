import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from db_connection import get_connection

COLORS = ['#3b82f6', '#22c55e', '#f59e0b', '#ef4444',
          '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16']


def chart_spending_by_category(user_id):
    """Pie chart: proportion of spending per category for a user."""
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT ec.CategoryName, SUM(ex.Amount) "
            "FROM Expenses ex "
            "JOIN ExpenseCategories ec ON ex.CategoryID = ec.CategoryID "
            "WHERE ex.UserID = %s "
            "GROUP BY ec.CategoryName "
            "ORDER BY SUM(ex.Amount) DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        if not rows:
            print("  No expense data to chart.")
            return

        labels  = [r[0] for r in rows]
        amounts = [float(r[1]) for r in rows]

        fig, ax = plt.subplots(figsize=(8, 6))
        ax.pie(amounts, labels=labels, colors=COLORS[:len(labels)],
               autopct='%1.1f%%', startangle=140,
               wedgeprops=dict(edgecolor='white', linewidth=1.5))
        ax.set_title(f'Spending by Category - User #{user_id}', fontsize=14, fontweight='bold', pad=15)
        plt.tight_layout()
        filename = f'chart_category_user{user_id}.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.show()
        print(f"  Chart saved: {filename}")
    finally:
        cursor.close()
        conn.close()


def chart_monthly_comparison(user_id):
    """Bar chart: monthly income vs expense comparison."""
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT MONTH(IncomeDate), SUM(Amount) FROM Income "
            "WHERE UserID = %s GROUP BY MONTH(IncomeDate) ORDER BY MONTH(IncomeDate)",
            (user_id,)
        )
        income_by_month = {r[0]: float(r[1]) for r in cursor.fetchall()}

        cursor.execute(
            "SELECT MONTH(ExpenseDate), SUM(Amount) FROM Expenses "
            "WHERE UserID = %s GROUP BY MONTH(ExpenseDate) ORDER BY MONTH(ExpenseDate)",
            (user_id,)
        )
        expense_by_month = {r[0]: float(r[1]) for r in cursor.fetchall()}

        months   = sorted(set(list(income_by_month) + list(expense_by_month)))
        income   = [income_by_month.get(m, 0)  for m in months]
        expense  = [expense_by_month.get(m, 0) for m in months]

        x = range(len(months))
        w = 0.35
        fig, ax = plt.subplots(figsize=(10, 6))
        bars_i = ax.bar([i - w/2 for i in x], income,  w, label='Income',  color='#22c55e', edgecolor='white')
        bars_e = ax.bar([i + w/2 for i in x], expense, w, label='Expense', color='#ef4444', edgecolor='white')

        for bar in bars_i:
            h = bar.get_height()
            if h > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, h + 100000,
                        f'{h/1e6:.1f}M', ha='center', va='bottom', fontsize=9, color='#166534')
        for bar in bars_e:
            h = bar.get_height()
            if h > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, h + 100000,
                        f'{h/1e6:.1f}M', ha='center', va='bottom', fontsize=9, color='#991b1b')

        ax.set_xticks(list(x))
        ax.set_xticklabels([f'Month {m}' for m in months])
        ax.set_xlabel('Month')
        ax.set_ylabel('Amount (VND)')
        ax.set_title(f'Monthly Income vs Expense - User #{user_id}', fontsize=14, fontweight='bold')
        ax.legend()
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v/1e6:.0f}M'))
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        plt.tight_layout()
        filename = f'chart_monthly_user{user_id}.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.show()
        print(f"  Chart saved: {filename}")
    finally:
        cursor.close()
        conn.close()


def chart_balance_all_users():
    """Horizontal bar chart: current balance comparison across all users."""
    conn = get_connection()
    if not conn:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT u.UserName, ba.BankName, ba.Balance "
            "FROM BankAccounts ba "
            "JOIN Users u ON ba.UserID = u.UserID "
            "ORDER BY ba.Balance DESC"
        )
        rows = cursor.fetchall()
        if not rows:
            print("  No data to chart.")
            return

        labels   = [f"{r[0]} ({r[1]})" for r in rows]
        balances = [float(r[2]) for r in rows]

        fig, ax = plt.subplots(figsize=(9, 5))
        bars = ax.barh(labels, balances, color=COLORS[:len(labels)], edgecolor='white', height=0.5)

        for bar, val in zip(bars, balances):
            ax.text(val + max(balances) * 0.01, bar.get_y() + bar.get_height() / 2,
                    f'{val/1e6:.1f}M VND', va='center', fontsize=10)

        ax.set_xlabel('Balance (VND)')
        ax.set_title('Bank Account Balance - All Users', fontsize=14, fontweight='bold')
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'{v/1e6:.0f}M'))
        ax.spines[['top', 'right']].set_visible(False)
        ax.invert_yaxis()
        plt.tight_layout()
        plt.savefig('chart_balance_all.png', dpi=150, bbox_inches='tight')
        plt.show()
        print("  Chart saved: chart_balance_all.png")
    finally:
        cursor.close()
        conn.close()
