import streamlit as st
import pandas as pd
from datetime import date

from database import init_db
from tasks import (
    add_task,
    get_all_tasks,
    update_task_status,
    delete_task,
    edit_task
)
from expenses import (
    add_expense,
    get_all_expenses,
    delete_expense,
    edit_expense
)
from dashboard import show_dashboard


# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="StudentPlanner",
    page_icon="📚",
    layout="wide"
)

init_db()


# ==================================
# SIDEBAR NAVIGATION
# ==================================

st.sidebar.markdown("## 🎓 StudentPlanner")
st.sidebar.caption("Manage Tasks. Track Expenses.")

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Task Manager",
        "Expense Tracker",
        "About StudentPlanner"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Your Student Productivity Manager")


# ==================================
# DASHBOARD PAGE
# ==================================

if page == "Dashboard":

    show_dashboard()


# ==================================
# TASK MANAGER PAGE
# ==================================

elif page == "Task Manager":

    st.title("📚 Task Manager")
    st.caption("Stay organised and never miss an assignment deadline.")

    st.divider()

    # Task overview
    st.subheader("📊 Task Overview")

    all_tasks = get_all_tasks()

    total_tasks = len(all_tasks)

    completed_tasks = sum(
        1 for task in all_tasks if task[5] == "Completed"
    )

    pending_tasks = total_tasks - completed_tasks

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tasks", total_tasks)
    col2.metric("Pending Tasks", pending_tasks)
    col3.metric("Completed Tasks", completed_tasks)

    st.divider()

    # Add new task
    st.subheader("➕ Add a New Task")

    with st.form("add_task_form", clear_on_submit=True):

        title = st.text_input(
            "Task Name",
            placeholder="Example: Complete Python assignment"
        )

        subject = st.selectbox(
            "Subject",
            [
                "Python",
                "Mathematics",
                "Physics",
                "Electronics",
                "Other"
            ]
        )

        due_date = st.date_input(
            "Deadline",
            value=date.today()
        )

        priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High"]
        )

        submitted = st.form_submit_button(
            "Add Task",
            use_container_width=True
        )

        if submitted:

            if not title.strip():
                st.error("Please enter a task name.")

            elif due_date < date.today():
                st.error("Deadline cannot be in the past.")

            else:
                add_task(
                    title.strip(),
                    subject,
                    due_date.isoformat(),
                    priority
                )

                st.success("Task added successfully!")
                st.rerun()

    st.divider()

    # Display tasks
    st.subheader("📋 Your Tasks")
    st.caption("View, manage and track your assignments.")

    filter_status = st.selectbox(
        "Filter Tasks",
        ["All", "Pending", "Completed"]
    )

    all_tasks = get_all_tasks()

    if filter_status == "Pending":

        visible_tasks = [
            task for task in all_tasks if task[5] == "Pending"
        ]

    elif filter_status == "Completed":

        visible_tasks = [
            task for task in all_tasks if task[5] == "Completed"
        ]

    else:

        visible_tasks = all_tasks

    if not visible_tasks:
        st.info("No tasks found. Add your first task!")

    for task in visible_tasks:

        task_id, title, subject, due_date, priority, status = task

        with st.container(border=True):

            col1, col2, col3 = st.columns([4, 2, 2])

            with col1:

                st.write(f"**{title}**")

                st.caption(
                    f"Subject: {subject} | Deadline: {due_date}"
                )

            with col2:

                st.write(f"Priority: {priority}")
                st.write(f"Status: {status}")

            with col3:

                if status == "Pending":

                    if st.button(
                        "Mark Completed",
                        key=f"complete_{task_id}"
                    ):

                        update_task_status(task_id, "Completed")
                        st.rerun()

                else:

                    if st.button(
                        "Mark Pending",
                        key=f"pending_{task_id}"
                    ):

                        update_task_status(task_id, "Pending")
                        st.rerun()

                if st.button(
                    "Delete",
                    key=f"delete_{task_id}"
                ):
                    st.session_state[
                        f"confirm_delete_{task_id}"
                    ] = True

            # Delete confirmation
            if st.session_state.get(
                f"confirm_delete_{task_id}", False
            ):

                st.warning(
                    f"Are you sure you want to delete '{title}'?"
                )

                confirm_col1, confirm_col2 = st.columns(2)

                with confirm_col1:

                    if st.button(
                        "Confirm Delete",
                        key=f"confirm_{task_id}"
                    ):

                        delete_task(task_id)

                        del st.session_state[
                            f"confirm_delete_{task_id}"
                        ]

                        st.rerun()

                with confirm_col2:

                    if st.button(
                        "Cancel",
                        key=f"cancel_{task_id}"
                    ):

                        del st.session_state[
                            f"confirm_delete_{task_id}"
                        ]

                        st.rerun()

            # Edit task
            with st.expander("✏️ Edit Task"):

                subjects = [
                    "Python",
                    "Mathematics",
                    "Physics",
                    "Electronics",
                    "Other"
                ]

                priorities = ["Low", "Medium", "High"]

                with st.form(f"edit_task_form_{task_id}"):

                    edited_title = st.text_input(
                        "Task Name",
                        value=title
                    )

                    edited_subject = st.selectbox(
                        "Subject",
                        subjects,
                        index=subjects.index(subject)
                        if subject in subjects else 0
                    )

                    edited_due_date = st.date_input(
                        "Deadline",
                        value=date.fromisoformat(str(due_date))
                    )

                    edited_priority = st.selectbox(
                        "Priority",
                        priorities,
                        index=priorities.index(priority)
                        if priority in priorities else 0
                    )

                    update_task = st.form_submit_button(
                        "Save Changes",
                        use_container_width=True
                    )

                    if update_task:

                        if not edited_title.strip():

                            st.error("Task name cannot be empty.")

                        elif edited_due_date < date.today():

                            st.error("Deadline cannot be in the past.")

                        else:

                            edit_task(
                                task_id,
                                edited_title.strip(),
                                edited_subject,
                                edited_due_date.isoformat(),
                                edited_priority
                            )

                            st.success("Task updated successfully!")
                            st.rerun()


# ==================================
# EXPENSE TRACKER PAGE
# ==================================

elif page == "Expense Tracker":

    st.title("💰 Expense Tracker")
    st.caption("Keep track of your daily spending.")

    st.divider()

    # Add new expense
    st.subheader("➕ Add New Expense")

    with st.form("expense_form", clear_on_submit=True):

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            step=10.0
        )

        category = st.selectbox(
            "Expense Category",
            [
                "Food",
                "Travel",
                "Education",
                "Shopping",
                "Entertainment",
                "Other"
            ]
        )

        description = st.text_input(
            "Description",
            placeholder="Example: College lunch"
        )

        expense_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        submitted = st.form_submit_button(
            "Save Expense",
            use_container_width=True
        )

        if submitted:

            if amount <= 0:

                st.error("Amount must be greater than zero.")

            elif not description.strip():

                st.error("Please enter an expense description.")

            elif expense_date > date.today():

                st.error("Expense date cannot be in the future.")

            else:

                add_expense(
                    amount,
                    category,
                    description.strip(),
                    expense_date.isoformat()
                )

                st.success("Expense saved successfully!")
                st.rerun()

    st.divider()

    # Get expense records
    expenses = get_all_expenses()

    st.subheader("📊 Monthly Expense Summary")

    if expenses:

        expense_df = pd.DataFrame(
            expenses,
            columns=[
                "ID",
                "Amount",
                "Category",
                "Description",
                "Date"
            ]
        )

        expense_df["Date"] = pd.to_datetime(
            expense_df["Date"]
        )

        expense_df["Month"] = (
            expense_df["Date"].dt.strftime("%B %Y")
        )

        monthly_summary = (
            expense_df.groupby("Month")["Amount"]
            .sum()
            .reset_index()
        )

        monthly_summary.columns = [
            "Month",
            "Total Expenses (₹)"
        ]

        st.dataframe(
            monthly_summary,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Expense filters
        st.subheader("🔍 Filter Expenses")

        col1, col2 = st.columns(2)

        with col1:

            start_date = st.date_input(
                "From Date",
                value=date.today().replace(day=1),
                key="expense_start"
            )

        with col2:

            end_date = st.date_input(
                "To Date",
                value=date.today(),
                key="expense_end"
            )

        selected_categories = st.multiselect(
            "Select Categories",
            sorted(expense_df["Category"].unique()),
            default=sorted(expense_df["Category"].unique())
        )

        if start_date > end_date:

            st.error("Start date cannot be after end date.")

        else:

            filtered_df = expense_df[
                (expense_df["Date"].dt.date >= start_date)
                & (expense_df["Date"].dt.date <= end_date)
                & (expense_df["Category"].isin(selected_categories))
            ]

            st.metric(
                "Filtered Total",
                f"₹{filtered_df['Amount'].sum():,.2f}"
            )

            st.divider()

            st.subheader("📋 Expense History")

            if not filtered_df.empty:

                st.dataframe(
                    filtered_df[
                        ["Amount", "Category", "Description", "Date"]
                    ],
                    use_container_width=True,
                    hide_index=True
                )

                for expense in filtered_df.itertuples(index=False):

                    expense_id = expense.ID

                    with st.container(border=True):

                        st.write(f"**Expense #{expense_id}**")
                        st.write(f"Amount: ₹{expense.Amount:.2f}")
                        st.write(f"Category: {expense.Category}")
                        st.write(f"Description: {expense.Description}")

                        if st.button(
                            f"Delete Expense #{expense_id}",
                            key=f"expense_{expense_id}"
                        ):

                            st.session_state[
                                f"confirm_expense_{expense_id}"
                            ] = True

                        # Delete confirmation
                        if st.session_state.get(
                            f"confirm_expense_{expense_id}", False
                        ):

                            st.warning(
                                f"Are you sure you want to delete Expense #{expense_id}?"
                            )

                            confirm_col1, confirm_col2 = st.columns(2)

                            with confirm_col1:

                                if st.button(
                                    "Confirm Delete",
                                    key=f"confirm_expense_delete_{expense_id}"
                                ):

                                    delete_expense(expense_id)

                                    del st.session_state[
                                        f"confirm_expense_{expense_id}"
                                    ]

                                    st.rerun()

                            with confirm_col2:

                                if st.button(
                                    "Cancel",
                                    key=f"cancel_expense_delete_{expense_id}"
                                ):

                                    del st.session_state[
                                        f"confirm_expense_{expense_id}"
                                    ]

                                    st.rerun()

                        # Edit Expense
                        with st.expander("✏️ Edit Expense"):

                            categories = [
                                "Food",
                                "Travel",
                                "Education",
                                "Shopping",
                                "Entertainment",
                                "Other"
                            ]

                            with st.form(
                                f"edit_expense_form_{expense_id}"
                            ):

                                edited_amount = st.number_input(
                                    "Amount (₹)",
                                    min_value=0.01,
                                    value=float(expense.Amount),
                                    step=10.0
                                )

                                edited_category = st.selectbox(
                                    "Category",
                                    categories,
                                    index=categories.index(expense.Category)
                                    if expense.Category in categories else 0
                                )

                                edited_description = st.text_input(
                                    "Description",
                                    value=str(expense.Description)
                                )

                                edited_date = st.date_input(
                                    "Expense Date",
                                    value=expense.Date.date()
                                )

                                save_expense = st.form_submit_button(
                                    "Save Changes",
                                    use_container_width=True
                                )

                                if save_expense:

                                    if edited_amount <= 0:

                                        st.error(
                                            "Amount must be greater than zero."
                                        )

                                    elif not edited_description.strip():

                                        st.error(
                                            "Please enter a description."
                                        )

                                    elif edited_date > date.today():

                                        st.error(
                                            "Expense date cannot be in the future."
                                        )

                                    else:

                                        edit_expense(
                                            expense_id,
                                            edited_amount,
                                            edited_category,
                                            edited_description.strip(),
                                            edited_date.isoformat()
                                        )

                                        st.success(
                                            "Expense updated successfully!"
                                        )

                                        st.rerun()

            else:

                st.info("No expenses match these filters.")

    else:

        st.info("No expenses recorded yet. Add your first expense!")


# ==================================
# ABOUT PAGE
# ==================================

elif page == "About StudentPlanner":

    st.title("🎓 About StudentPlanner")
    st.caption("One platform. Better student productivity.")

    st.divider()

    st.header("Who We Are")

    st.write("""
    StudentPlanner is a student productivity management
    application designed to make everyday student life
    more organised and manageable.

    It brings academic task management and personal
    expense tracking together in one simple platform.
    """)

    st.divider()

    st.header("🎯 The Problem")

    st.write("""
    Students often struggle to manage academic deadlines
    and daily expenses separately.

    Important assignments can be forgotten, while daily
    expenses can become difficult to track.

    Managing these activities across different tools
    can be inconvenient and time-consuming.
    """)

    st.divider()

    st.header("💡 Our Solution")

    st.write("""
    StudentPlanner provides a single platform where students
    can organise their academic responsibilities and
    monitor their spending.

    With a simple dashboard and visual reports, students
    can understand their productivity and expenses more easily.
    """)

    st.divider()

    st.header("✨ Key Features")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("📚 Task Management")

        st.write("""
        - Add and manage academic tasks
        - Set assignment deadlines
        - Assign priority levels
        - Track task completion
        - Filter pending and completed tasks
        """)

    with col2:

        st.subheader("💰 Expense Tracking")

        st.write("""
        - Record daily expenses
        - Record daily expenses
        - Organise spending by category
        - Filter expenses by date
        - View monthly expense summaries
        - Analyse spending through charts
        """)

    st.divider()

    st.header("🚀 Our Objective")

    st.write("""
    Our goal is to make student life more organised
    by bringing academic task management and expense
    tracking together.

    StudentPlanner aims to help students manage their
    responsibilities, monitor their spending habits,
    and stay organised throughout their academic journey.
    """)

    st.divider()

    st.markdown(
        "<h3 style='text-align:center;'>📚 StudentPlanner</h3>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "Manage Tasks. Track Expenses. Stay Organised."
        "</p>",
        unsafe_allow_html=True
    )

    st.caption("College Hackathon Project")