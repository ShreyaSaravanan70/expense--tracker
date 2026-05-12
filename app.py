import streamlit as st
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
import os

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💸",
    layout="wide"
)

# ---------------- ELEGANT LIGHT CSS ----------------
st.markdown("""
<style>

/* Main Background */
[data-testid="stAppViewContainer"]{
    background:#f7f9fc;
    color:#1e293b;
}

/* Sidebar */
[data-testid="stSidebar"]{
    background-color:#ffffff;
    border-right:1px solid #e2e8f0;
}

/* Main Title */
h1{
    text-align:center;
    color:#2563eb;
    font-size:48px !important;
    font-weight:700;
}

/* Subheaders */
h3{
    color:#334155;
}

/* Inputs */
.stTextInput input,
.stNumberInput input,
.stDateInput input{
    background-color:#ffffff;
    border:1px solid #cbd5e1;
    border-radius:12px;
    color:#1e293b;
}

/* Dropdown */
.stSelectbox div[data-baseweb="select"]{
    background-color:#ffffff;
    border-radius:12px;
    border:1px solid #cbd5e1;
}

/* Buttons */
.stButton>button{
    background-color:#2563eb;
    color:white;
    border:none;
    border-radius:12px;
    height:3em;
    font-size:16px;
    font-weight:600;
}

.stButton>button:hover{
    background-color:#1d4ed8;
    color:white;
}

/* Metric Cards */
[data-testid="metric-container"]{
    background-color:white;
    border:1px solid #e2e8f0;
    padding:20px;
    border-radius:16px;
    box-shadow:0 2px 10px rgba(0,0,0,0.05);
}

/* Dataframe */
[data-testid="stDataFrame"]{
    background-color:white;
    border-radius:15px;
    padding:10px;
}

/* Progress Bar */
.stProgress > div > div > div > div{
    background-color:#2563eb;
}

/* Labels */
label{
    color:#334155 !important;
    font-weight:600;
}

.block-container{
    padding-top:2rem;
}

</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ----------------
st.title("💸 Expense Tracker")

# ---------------- FILE SETUP ----------------
FILE_NAME = "expenses.csv"

if os.path.exists(FILE_NAME):
    df = pd.read_csv(FILE_NAME)
else:
    df = pd.DataFrame(
        columns=["Date", "Reason", "Category", "Amount"]
    )

# ---------------- SIDEBAR ----------------
st.sidebar.header("Filter & Sort")

sort_option = st.sidebar.selectbox(
    "Sort By",
    ["Recent Date", "Highest Expense", "Lowest Expense"]
)

month_filter = st.sidebar.selectbox(
    "Select Month",
    ["All"] + list(df["Date"].str[:7].unique()) if not df.empty else ["All"]
)

# ---------------- ADD EXPENSE ----------------
st.subheader("➕ Add Expense")

with st.form("expense_form"):

    expense_date = st.date_input("Date")

    reason = st.text_input("Reason")

    category = st.selectbox(
        "Category",
        ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Other"]
    )

    amount = st.number_input(
        "Amount (₹)",
        min_value=1.0,
        step=1.0
    )

    submit = st.form_submit_button("Save Expense")

    if submit:

        new_data = pd.DataFrame([{
            "Date": str(expense_date),
            "Reason": reason,
            "Category": category,
            "Amount": amount
        }])

        df = pd.concat([df, new_data], ignore_index=True)

        df.to_csv(FILE_NAME, index=False)

        st.success("Expense Saved!")

# ---------------- FILTER MONTH ----------------
if month_filter != "All":
    df = df[df["Date"].str.startswith(month_filter)]

# ---------------- SORTING ----------------
if sort_option == "Highest Expense":
    df = df.sort_values(by="Amount", ascending=False)

elif sort_option == "Lowest Expense":
    df = df.sort_values(by="Amount", ascending=True)

else:
    df = df.sort_values(by="Date", ascending=False)

# ---------------- SHOW DATA ----------------
st.subheader("📋 Expense History")

if not df.empty:

    st.dataframe(df, use_container_width=True)

    # ---------------- METRICS ----------------
    total_expense = df["Amount"].sum()

    col1, col2 = st.columns(2)

    with col1:
        st.metric("💸 Total Expense", f"₹ {total_expense:.2f}")

    with col2:
        st.metric("📌 Total Entries", len(df))

    # ---------------- DELETE EXPENSE ----------------
    st.subheader("🗑 Delete Expense")

    delete_index = st.selectbox(
        "Select Row Number to Delete",
        df.index
    )

    if st.button("Delete Selected Expense"):

        df = df.drop(delete_index)

        df.to_csv(FILE_NAME, index=False)

        st.warning("Expense Deleted!")

        st.rerun()

    # ---------------- PIE CHART ----------------
    st.subheader("🥧 Category-wise Expenses")

    category_chart = df.groupby("Category")["Amount"].sum()

    fig1, ax1 = plt.subplots(figsize=(1,1))

    ax1.pie(
        category_chart,
        labels=category_chart.index,
        autopct='%1.1f%%',
        startangle=90,
        textprops={'fontsize': 4}
    )

    ax1.axis('equal')

    st.pyplot(fig1)

   # ---------------- MONTHLY LINE GRAPH ----------------
    st.subheader("📈 Monthly Expense Trend")

    monthly_chart = (
    df.groupby(df["Date"].str[:7])["Amount"]
    .sum()
)

    monthly_df = monthly_chart.reset_index()
    monthly_df.columns = ["Month", "Amount"]

    fig2, ax2 = plt.subplots(figsize=(6,3))

    ax2.plot(
    monthly_df["Month"],
    monthly_df["Amount"],
    marker='o',
    linewidth=2
)

    ax2.set_xlabel("Month", fontsize=4)
    ax2.set_ylabel("Expense (₹)", fontsize=4)

    ax2.tick_params(axis='x', labelsize=4)
    ax2.tick_params(axis='y', labelsize=4)

    st.pyplot(fig2)
    # ---------------- HIGHEST EXPENSE ----------------
    highest = df.loc[df["Amount"].idxmax()]

    st.info(
        f"Highest expense: ₹{highest['Amount']} "
        f"for {highest['Reason']}"
    )

else:
    st.warning("No expenses added yet.")