from database import get_connection


# 1. Add a new expense
def add_expense(amount, category, description, expense_date):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses (amount, category, description, expense_date)
        VALUES (?, ?, ?, ?)
    """, (amount, category, description, expense_date))

    conn.commit()
    conn.close()


# 2. Get all expenses
def get_all_expenses():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, amount, category, description, expense_date
        FROM expenses
        ORDER BY expense_date DESC, id DESC
    """)

    expenses = cursor.fetchall()

    conn.close()

    return expenses


# 3. Delete an expense
def delete_expense(expense_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM expenses
        WHERE id = ?
    """, (expense_id,))

    conn.commit()
    conn.close()


# 4. Update an expense
def edit_expense(expense_id, amount, category, description, expense_date):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE expenses
        SET amount = ?, category = ?, description = ?, expense_date = ?
        WHERE id = ?
    """, (amount, category, description, expense_date, expense_id))

    conn.commit()
    conn.close()