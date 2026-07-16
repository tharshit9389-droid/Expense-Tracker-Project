import sqlite3
import pandas as pd
from datetime import datetime

DB_FILE = "expense_tracker.db"

def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the SQLite database schemas."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Transactions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL CHECK(type IN ('Income', 'Expense')),
                amount REAL NOT NULL CHECK(amount >= 0),
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                payment_method TEXT NOT NULL,
                description TEXT
            )
        """)
        
        # Budgets table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                category TEXT PRIMARY KEY,
                amount REAL NOT NULL CHECK(amount >= 0)
            )
        """)
        
        # Savings Goals table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                target_amount REAL NOT NULL CHECK(target_amount > 0),
                current_amount REAL NOT NULL DEFAULT 0.0 CHECK(current_amount >= 0),
                target_date TEXT NOT NULL
            )
        """)
        
        conn.commit()

# --- Transactions Functions ---

def add_transaction(t_type, amount, category, date, payment_method, description):
    """Adds a new transaction to the database."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO transactions (type, amount, category, date, payment_method, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (t_type, amount, category, date, payment_method, description))
        conn.commit()

def get_all_transactions():
    """Returns all transactions as a Pandas DataFrame."""
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM transactions ORDER BY date DESC, id DESC", conn)
        return df

def update_transaction(t_id, t_type, amount, category, date, payment_method, description):
    """Updates an existing transaction by ID."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE transactions
            SET type = ?, amount = ?, category = ?, date = ?, payment_method = ?, description = ?
            WHERE id = ?
        """, (t_type, amount, category, date, payment_method, description, t_id))
        conn.commit()

def delete_transaction(t_id):
    """Deletes a transaction by ID."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transactions WHERE id = ?", (t_id,))
        conn.commit()

def get_kpis():
    """Calculates dashboard KPIs: Total Income, Total Expenses, Total Savings, Net Balance."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'Income'")
        total_income = cursor.fetchone()[0] or 0.0
        
        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'Expense'")
        total_expense = cursor.fetchone()[0] or 0.0
        
        net_balance = total_income - total_expense
        savings_rate = (net_balance / total_income * 100) if total_income > 0 else 0.0
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_balance": net_balance,
            "savings_rate": savings_rate
        }

def get_category_spending():
    """Aggregates spending (Expenses) by Category."""
    with get_connection() as conn:
        query = """
            SELECT category, SUM(amount) as amount 
            FROM transactions 
            WHERE type = 'Expense' 
            GROUP BY category
            ORDER BY amount DESC
        """
        return pd.read_sql_query(query, conn)

def get_monthly_trend():
    """Aggregates income and expenses by month (YYYY-MM)."""
    with get_connection() as conn:
        # Check SQLite strftime or just date substring
        query = """
            SELECT SUBSTR(date, 1, 7) as month, type, SUM(amount) as amount
            FROM transactions
            GROUP BY month, type
            ORDER BY month ASC
        """
        df = pd.read_sql_query(query, conn)
        if df.empty:
            return pd.DataFrame(columns=["month", "Income", "Expense"])
        
        # Pivot table to have Income and Expense columns
        df_pivot = df.pivot(index='month', columns='type', values='amount').reset_index()
        df_pivot = df_pivot.fillna(0.0)
        
        # Ensure columns exist even if one type has no transactions
        if 'Income' not in df_pivot.columns:
            df_pivot['Income'] = 0.0
        if 'Expense' not in df_pivot.columns:
            df_pivot['Expense'] = 0.0
            
        return df_pivot[['month', 'Income', 'Expense']]

def get_payment_method_distribution():
    """Aggregates transaction sums by payment method."""
    with get_connection() as conn:
        query = """
            SELECT payment_method, type, SUM(amount) as amount
            FROM transactions
            GROUP BY payment_method, type
        """
        return pd.read_sql_query(query, conn)

# --- Budgets Functions ---

def set_budget(category, amount):
    """Sets or updates a monthly budget for a category."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO budgets (category, amount)
            VALUES (?, ?)
            ON CONFLICT(category) DO UPDATE SET amount = excluded.amount
        """, (category, amount))
        conn.commit()

def get_all_budgets():
    """Returns all budgets as a Pandas DataFrame."""
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM budgets ORDER BY category ASC", conn)

def delete_budget(category):
    """Deletes a budget for a specific category."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM budgets WHERE category = ?", (category,))
        conn.commit()

def get_budget_vs_spending():
    """Compares actual monthly spending against category budgets."""
    current_month = datetime.now().strftime("%Y-%m")
    with get_connection() as conn:
        query = f"""
            SELECT 
                b.category, 
                b.amount as budget_limit, 
                COALESCE(SUM(t.amount), 0.0) as actual_spent
            FROM budgets b
            LEFT JOIN transactions t ON b.category = t.category 
                AND t.type = 'Expense' 
                AND SUBSTR(t.date, 1, 7) = '{current_month}'
            GROUP BY b.category
        """
        df = pd.read_sql_query(query, conn)
        df['remaining'] = df['budget_limit'] - df['actual_spent']
        df['pct_used'] = (df['actual_spent'] / df['budget_limit'] * 100).round(1)
        return df

# --- Savings Goals Functions ---

def add_goal(name, target_amount, current_amount, target_date):
    """Adds a savings goal."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO goals (name, target_amount, current_amount, target_date)
            VALUES (?, ?, ?, ?)
        """, (name, target_amount, current_amount, target_date))
        conn.commit()

def get_all_goals():
    """Returns savings goals."""
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM goals ORDER BY target_date ASC", conn)

def update_goal_progress(goal_id, current_amount):
    """Updates progress for a savings goal."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE goals
            SET current_amount = ?
            WHERE id = ?
        """, (current_amount, goal_id))
        conn.commit()

def delete_goal(goal_id):
    """Deletes a goal."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        conn.commit()

# --- Data Settings Functions ---

def clear_database():
    """Wipes all databases clean."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transactions")
        cursor.execute("DELETE FROM budgets")
        cursor.execute("DELETE FROM goals")
        conn.commit()

def import_csv(df):
    """Imports transactions from a CSV file pandas DataFrame after structure checks."""
    required_cols = {'type', 'amount', 'category', 'date', 'payment_method', 'description'}
    if not required_cols.issubset(df.columns):
        raise ValueError(f"CSV is missing required columns: {required_cols - set(df.columns)}")
        
    with get_connection() as conn:
        cursor = conn.cursor()
        for _, row in df.iterrows():
            cursor.execute("""
                INSERT INTO transactions (type, amount, category, date, payment_method, description)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                str(row['type']).capitalize(),
                float(row['amount']),
                str(row['category']),
                str(row['date']),
                str(row['payment_method']),
                str(row['description']) if pd.notna(row['description']) else ''
            ))
        conn.commit()
