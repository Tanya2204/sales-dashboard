"""Interactive sales dashboard built with Streamlit.

Run with:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import streamlit as st

from generate_data import generate

DATA_PATH = Path("data/sales_data.csv")
REQUIRED_COLUMNS = {
    "order_id", "order_date", "region", "category",
    "product", "units", "unit_price", "discount", "revenue",
}

st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def load_default() -> pd.DataFrame:
    """Use data/sales_data.csv if present, otherwise generate sample data."""
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)
    return generate()


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


# ---------- Data source ----------
st.title("📊 Sales Dashboard")
st.caption("Sample data is synthetic and randomly generated - it is not real sales data.")

uploaded = st.sidebar.file_uploader("Use your own CSV (optional)", type="csv")
if uploaded is not None:
    raw = pd.read_csv(uploaded)
    missing = REQUIRED_COLUMNS - set(raw.columns)
    if missing:
        st.sidebar.error(f"Missing columns: {', '.join(sorted(missing))}")
        st.stop()
else:
    raw = load_default()

df = prepare(raw)

# ---------- Filters ----------
st.sidebar.header("Filters")
min_date, max_date = df["order_date"].min().date(), df["order_date"].max().date()
date_range = st.sidebar.date_input("Order date", (min_date, max_date), min_value=min_date, max_value=max_date)
regions = st.sidebar.multiselect("Region", sorted(df["region"].unique()), default=sorted(df["region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
else:
    start = end = date_range[0] if isinstance(date_range, tuple) else date_range

mask = (
    df["order_date"].between(pd.Timestamp(start), pd.Timestamp(end))
    & df["region"].isin(regions)
    & df["category"].isin(categories)
)
view = df[mask]

if view.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# ---------- KPIs ----------
total_revenue = view["revenue"].sum()
orders = view["order_id"].nunique()
units = int(view["units"].sum())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total revenue", f"{total_revenue:,.0f}")
k2.metric("Orders", f"{orders:,}")
k3.metric("Units sold", f"{units:,}")
k4.metric("Avg. order value", f"{total_revenue / orders:,.2f}")

st.divider()

# ---------- Charts ----------
left, right = st.columns(2)

with left:
    st.subheader("Monthly revenue")
    monthly = view.set_index("order_date")["revenue"].resample("MS").sum()
    monthly.index = monthly.index.strftime("%Y-%m")
    st.line_chart(monthly)

with right:
    st.subheader("Revenue by category")
    st.bar_chart(view.groupby("category")["revenue"].sum().sort_values(ascending=False))

left2, right2 = st.columns(2)

with left2:
    st.subheader("Revenue by region")
    st.bar_chart(view.groupby("region")["revenue"].sum().sort_values(ascending=False))

with right2:
    st.subheader("Top 10 products")
    top = (
        view.groupby(["product", "category"], as_index=False)
        .agg(revenue=("revenue", "sum"), units=("units", "sum"))
        .sort_values("revenue", ascending=False)
        .head(10)
    )
    st.dataframe(top, hide_index=True, width="stretch")

with st.expander("View filtered orders"):
    st.dataframe(view.sort_values("order_date", ascending=False), hide_index=True, width="stretch")
    st.download_button(
        "Download filtered data as CSV",
        view.to_csv(index=False).encode("utf-8"),
        file_name="filtered_sales.csv",
        mime="text/csv",
    )
