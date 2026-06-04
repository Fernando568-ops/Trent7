import streamlit as st
import requests
import pandas as pd

st.set_page_config(
    page_title="Financial AI Analyzer",
    layout="wide"
)

st.title("💼 Financial AI Analyzer")

# =====================================
# FUNCTIONS
# =====================================

def calculate_dso(ar, revenue):
    return (ar / revenue) * 365 if revenue else 0

def calculate_dio(inv, cogs):
    return (inv / cogs) * 365 if cogs else 0

def calculate_dpo(ap, cogs):
    return (ap / cogs) * 365 if cogs else 0

def calculate_ccc(dso, dio, dpo):
    return dso + dio - dpo


def ai_analysis(dso, dio, dpo, ccc):

    API_KEY = st.secrets["API_KEY"]

    prompt = f"""
You are a professional financial analyst.

Analyze the following metrics:

DSO: {dso:.2f}
DIO: {dio:.2f}
DPO: {dpo:.2f}
CCC: {ccc:.2f}

Provide:
1. Diagnosis
2. Risks
3. Recommendations
"""

    try:

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "meta-llama/llama-3-8b-instruct",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            },
            timeout=60
        )

        data = response.json()

        if "choices" not in data:
            return f"API ERROR: {data}"

        return data["choices"][0]["message"]["content"]

    except Exception as e:
        return f"ERROR: {e}"


# =====================================
# TABS
# =====================================

tab1, tab2 = st.tabs([
    "📊 Cash Conversion Cycle",
    "👥 Workforce Planner"
])

# =====================================
# TAB 1 - CCC
# =====================================

with tab1:

    st.header("Cash Conversion Cycle Analysis")

    revenue = st.number_input(
        "Revenue",
        min_value=0.0,
        key="revenue"
    )

    cogs = st.number_input(
        "COGS",
        min_value=0.0,
        key="cogs"
    )

    accounts_receivable = st.number_input(
        "Accounts Receivable",
        min_value=0.0,
        key="ar"
    )

    inventory = st.number_input(
        "Inventory",
        min_value=0.0,
        key="inventory"
    )

    accounts_payable = st.number_input(
        "Accounts Payable",
        min_value=0.0,
        key="ap"
    )

    if st.button("Run AI Analysis"):

        dso = calculate_dso(accounts_receivable, revenue)
        dio = calculate_dio(inventory, cogs)
        dpo = calculate_dpo(accounts_payable, cogs)

        ccc = calculate_ccc(dso, dio, dpo)

        st.subheader("Results")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("DSO", f"{dso:.2f}")
        col2.metric("DIO", f"{dio:.2f}")
        col3.metric("DPO", f"{dpo:.2f}")
        col4.metric("CCC", f"{ccc:.2f}")

        with st.spinner("Analyzing..."):

            result = ai_analysis(
                dso,
                dio,
                dpo,
                ccc
            )

            st.subheader("AI Analysis")

            st.text_area(
                "Analysis",
                value=result,
                height=350
            )

# =====================================
# TAB 2 - WORKFORCE
# =====================================

with tab2:

    st.header("Workforce Planner")

    revenue2 = st.number_input(
        "Revenue",
        min_value=0.0,
        key="workforce_revenue"
    )

    tax_rate = st.number_input(
        "Tax Rate (%)",
        min_value=0.0,
        max_value=100.0,
        value=10.0
    )

    other_spending = st.number_input(
        "Other Spending",
        min_value=0.0
    )

    st.subheader("Employee Table")

    employee_data = pd.DataFrame(
        {
            "Employee": ["Employee 1"],
            "Salary": [5000.0]
        }
    )

    edited_df = st.data_editor(
        employee_data,
        num_rows="dynamic",
        use_container_width=True
    )

    total_employees = len(edited_df)

    total_payroll = edited_df["Salary"].sum()

    tax_amount = revenue2 * (tax_rate / 100)

    profit = (
        revenue2
        - tax_amount
        - total_payroll
        - other_spending
    )

    st.subheader("Workforce Metrics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Employees",
        total_employees
    )

    col2.metric(
        "Payroll",
        f"${total_payroll:,.2f}"
    )

    col3.metric(
        "Tax",
        f"${tax_amount:,.2f}"
    )

    col4.metric(
        "Profit",
        f"${profit:,.2f}"
    )

    st.subheader("Employee Salary Breakdown")

    st.dataframe(
        edited_df,
        use_container_width=True
    )