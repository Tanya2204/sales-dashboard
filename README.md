# 📊 Sales Dashboard

An interactive sales dashboard built with **Python, Pandas and Streamlit**. Filter by date, region and category to explore revenue trends, best-selling products and order metrics.

> **Note:** the bundled sample data is **synthetic** (randomly generated with a fixed seed). It is not real sales data.

## Features

- KPI cards: total revenue, orders, units sold, average order value
- Monthly revenue trend
- Revenue by category and by region
- Top 10 products table
- Sidebar filters (date range, region, category)
- Upload your own CSV, or download the filtered data

## Run it locally

```bash
git clone https://github.com/Tanya2204/sales-dashboard.git
cd sales-dashboard
pip install -r requirements.txt
streamlit run app.py
```

The app generates sample data on first run. To write the sample data to a CSV file instead:

```bash
python generate_data.py   # creates data/sales_data.csv
```

## Using your own data

Upload a CSV from the sidebar with these columns:

`order_id, order_date, region, category, product, units, unit_price, discount, revenue`

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit dashboard |
| `generate_data.py` | Creates the synthetic sample dataset |
| `requirements.txt` | Python dependencies |

## Ideas for next steps

- Add profit margin and customer-level metrics
- Forecast monthly revenue
- Deploy on Streamlit Community Cloud
