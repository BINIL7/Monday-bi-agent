import streamlit as st
import requests
import pandas as pd

# CONFIG
API_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJ0aWQiOjYyNjQ3Nzc5NywiYWFpIjoxMSwidWlkIjoxMDAzNjAyNDgsImlhZCI6IjIwMjYtMDItMjZUMTg6MDU6MDguNzIzWiIsInBlciI6Im1lOndyaXRlIiwiYWN0aWQiOjMzOTgyMTY1LCJyZ24iOiJhcHNlMiJ9.b0U0yIR6afRuYY20uGIFyLQYOFkfRYbsojCdopw82_w"
DEALS_BOARD_ID = 5026874008
WORKORDER_BOARD_ID = 5026874601
API_URL = "https://api.monday.com/v2"

HEADERS = {
    "Authorization": API_TOKEN,
    "Content-Type": "application/json"
}

# SESSION
if "last_intent" not in st.session_state:
    st.session_state.last_intent = None

if "last_sector" not in st.session_state:
    st.session_state.last_sector = None


# FETCH BOARD 
def fetch_board(board_id):
    st.info(f"Agent Action → Calling Monday API for board: {board_id}")

    query = f"""
    {{
      boards(ids: {board_id}) {{
        columns {{ id title }}
        items_page {{
          items {{
            name
            column_values {{ id text }}
          }}
        }}
      }}
    }}
    """

    try:
        response = requests.post(API_URL, json={"query": query}, headers=HEADERS)
        data = response.json()

        boards = data.get("data", {}).get("boards", [])
        if not boards:
            return pd.DataFrame()

        column_map = {col["id"]: col["title"] for col in boards[0]["columns"]}

        rows = []
        for item in boards[0]["items_page"]["items"]:
            row = {"Item Name": item["name"]}
            for col in item["column_values"]:
                row[column_map.get(col["id"], col["id"])] = col["text"]
            rows.append(row)

        return pd.DataFrame(rows)

    except Exception:
        st.error("Error fetching board data.")
        return pd.DataFrame()


# CLEAN NUMBERS 
def clean_numbers(df):
    for col in df.columns:
        if any(k in col.lower() for k in ["revenue", "value", "amount"]):
            df[col] = (
                df[col]
                .astype(str)
                .str.replace("₹", "", regex=False)
                .str.replace(",", "", regex=False)
                .str.replace("N/A", "", regex=False)
                .str.strip()
            )
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


# COLUMN DETECTION 
def find_revenue_column(df):
    for col in df.columns:
        if any(k in col.lower() for k in ["revenue", "value", "amount"]):
            return col
    return None


def find_sector_column(df):
    for col in df.columns:
        if "sector" in col.lower():
            return col
    return None


# UI 
st.title("Business AI Agent")
st.write("Live founder-level business intelligence powered by Monday.com")

question = st.text_input("Ask business question")

if question:

    q = question.lower().strip()

    # LIVE FETCH EACH TIME (No caching as required)
    deals_df = clean_numbers(fetch_board(DEALS_BOARD_ID))
    work_df = clean_numbers(fetch_board(WORKORDER_BOARD_ID))

    if deals_df.empty and work_df.empty:
        st.error("No data available from boards.")
        st.stop()

    # Data quality notice
    if deals_df.isna().sum().sum() > 0 or work_df.isna().sum().sum() > 0:
        st.warning("Some records contained invalid or missing numeric values and were handled safely.")

    revenue_col_deals = find_revenue_column(deals_df)
    revenue_col_work = find_revenue_column(work_df)
    sector_col = find_sector_column(deals_df)

    # INTENT DETECTION

    # OVERALL SUMMARY 
    if any(k in q for k in ["overall", "summary", "overview", "how are we doing", "business performance"]):

        st.session_state.last_intent = "overall"

        deals_rev = deals_df[revenue_col_deals].sum() if revenue_col_deals else 0
        work_rev = work_df[revenue_col_work].sum() if revenue_col_work else 0
        total_rev = deals_rev + work_rev

        st.subheader("Overall Business Summary")
        st.write("Total Deals:", len(deals_df))
        st.write("Total Work Orders:", len(work_df))
        st.write("Total Revenue:", round(total_rev, 2))

    # TOTAL REVENUE 
    elif "revenue" in q:

        st.session_state.last_intent = "revenue"

        deals_rev = deals_df[revenue_col_deals].sum() if revenue_col_deals else 0
        work_rev = work_df[revenue_col_work].sum() if revenue_col_work else 0
        total = deals_rev + work_rev

        st.subheader("Revenue Summary")
        st.write("Deals Revenue:", round(deals_rev, 2))
        st.write("Work Orders Revenue:", round(work_rev, 2))
        st.write("Total Revenue:", round(total, 2))

    # PIPELINE 
    elif "pipeline" in q or "deal" in q:

        st.session_state.last_intent = "pipeline"

        # Sector specific
        if "sector" in q and sector_col:

            words = q.split()
            sector_name = words[-1]   

            filtered = deals_df[
                deals_df[sector_col].str.lower() == sector_name.lower()
            ]

            pipeline_value = filtered[revenue_col_deals].sum() if revenue_col_deals else 0

            st.subheader(f"Pipeline Summary for {sector_name.title()} Sector")
            st.write("Total Deals:", len(filtered))
            st.write("Pipeline Value:", round(pipeline_value, 2))

        else:
            pipeline_value = deals_df[revenue_col_deals].sum() if revenue_col_deals else 0

            st.subheader("Overall Pipeline Summary")
            st.write("Total Deals:", len(deals_df))
            st.write("Total Pipeline Value:", round(pipeline_value, 2))

    # SECTOR PERFORMANCE
    elif "sector" in q and sector_col and revenue_col_deals:

        st.session_state.last_intent = "sector"

        summary = (
            deals_df
            .groupby(sector_col)[revenue_col_deals]
            .sum()
            .reset_index()
            .sort_values(by=revenue_col_deals, ascending=False)
        )

        st.subheader("Sector Performance")
        st.dataframe(summary, use_container_width=True)

    # WORK ORDERS
    elif "work" in q:

        st.session_state.last_intent = "work"

        work_rev = work_df[revenue_col_work].sum() if revenue_col_work else 0

        st.subheader("Work Orders Summary")
        st.write("Total Work Orders:", len(work_df))
        st.write("Work Orders Revenue:", round(work_rev, 2))

    else:
        st.info("Try asking about revenue, pipeline, sector performance, overall summary or work orders.")

# RAW DATA 
with st.expander("Raw Data"):
    if 'deals_df' in locals() and not deals_df.empty:
        st.write("Deals Board")
        st.dataframe(deals_df)
    if 'work_df' in locals() and not work_df.empty:
        st.write("Work Orders Board")
        st.dataframe(work_df)