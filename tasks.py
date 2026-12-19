from database import get_connection


# 1. Add a new task
def add_task(title, subject, due_date, priority):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tasks (title, subject, due_date, priority)
        VALUES (?, ?, ?, ?)
    """, (title, subject, due_date, priority))

    conn.commit()
    conn.close()


# 2. Get all tasks
def get_all_tasks():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, subject, due_date, priority, status
        FROM tasks
        ORDER BY due_date ASC
    """)

    tasks = cursor.fetchall()

    conn.close()

    return tasks


# 3. Update task status
def update_task_status(task_id, status):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks
        SET status = ?
        WHERE id = ?
    """, (status, task_id))

    conn.commit()
    conn.close()


# 4. Delete a task
def delete_task(task_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM tasks
        WHERE id = ?
    """, (task_id,))

    conn.commit()
    conn.close()


# 5. Edit an existing task
def edit_task(task_id, title, subject, due_date, priority):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks
        SET title = ?, subject = ?, due_date = ?, priority = ?
        WHERE id = ?
    """, (title, subject, due_date, priority, task_id))

    conn.commit()
    conn.close()