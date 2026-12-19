import streamlit as st
import pandas as pd
import plotly.express as px

from tasks import get_all_tasks
from expenses import get_all_expenses


def show_dashboard():

    # Dashboard heading
    st.title("🎓 StudentPlanner")
    st.caption("Your personal student productivity dashboard.")

    st.divider()

    # Get database records
    tasks = get_all_tasks()
    expenses = get_all_expenses()

    # Task calculations
    total_tasks = len(tasks)

    completed = sum(
        1 for task in tasks if task[5] == "Completed"
    )

    pending = total_tasks - completed

    progress = (
        completed / total_tasks * 100
        if total_tasks > 0 else 0
    )

    # Expense calculations
    total_expenses = sum(
        expense[1] for expense in expenses
    )

    # Dashboard metrics
    st.subheader("📊 Your Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tasks", total_tasks)
    col2.metric("Completed", completed)
    col3.metric("Pending", pending)
    col4.metric("Total Expenses", f"₹{total_expenses:,.2f}")

    st.divider()

    # Task progress
    st.subheader("📚 Task Progress")

    st.progress(progress / 100)

    st.write(f"Completion: {progress:.1f}%")

    st.divider()

    # Task status chart
    st.subheader("Task Status")

    if total_tasks > 0:

        task_data = pd.DataFrame({
            "Status": ["Completed", "Pending"],
            "Count": [completed, pending]
        })

        fig = px.pie(
            task_data,
            names="Status",
            values="Count",
            title="Task Completion Overview",
            hole=0.4,
            color_discrete_sequence=["#2563EB", "#93C5FD"]
        )

        fig.update_layout(
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Add some tasks to see your task chart.")

    st.divider()

    # Expense category chart
    st.subheader("💰 Expense Analysis")

    if expenses:

        expense_data = pd.DataFrame(
            expenses,
            columns=[
                "ID",
                "Amount",
                "Category",
                "Description",
                "Date"
            ]
        )

        category_data = (
            expense_data.groupby("Category")["Amount"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            category_data,
            x="Category",
            y="Amount",
            color="Category",
            title="Expenses by Category",
            labels={"Amount": "Amount (₹)"},
            color_discrete_sequence=["#2563EB", "#60A5FA", "#93C5FD"]
        )

        fig.update_layout(
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Add expenses to see your expense chart.")