"""Generate a synthetic sales dataset for the dashboard.

All numbers are randomly generated with a fixed seed, so the data is
reproducible but NOT real. Run it directly to write data/sales_data.csv:

    python generate_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

REGIONS = {"North": 1.0, "South": 0.8, "East": 1.2, "West": 0.9}

PRODUCTS = {
    "Electronics": {"Headphones": 80, "Smart Watch": 150, "Bluetooth Speaker": 60},
    "Furniture": {"Office Chair": 120, "Standing Desk": 300, "Bookshelf": 90},
    "Stationery": {"Notebook Pack": 12, "Pen Set": 8, "Desk Organiser": 20},
    "Clothing": {"T-Shirt": 15, "Hoodie": 40, "Sneakers": 70},
}


def generate(n_orders: int = 2000, seed: int = 42, year: int = 2025) -> pd.DataFrame:
    """Return a DataFrame of synthetic orders for one calendar year."""
    rng = np.random.default_rng(seed)

    days = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="D")
    # More orders towards the end of the year (a simple growth + festive-season bump).
    weights = np.linspace(1.0, 1.6, len(days))
    weights[days.month >= 11] *= 1.4
    weights = weights / weights.sum()

    dates = rng.choice(days, size=n_orders, p=weights)
    regions = rng.choice(list(REGIONS), size=n_orders, p=np.array(list(REGIONS.values())) / sum(REGIONS.values()))

    rows = []
    for i in range(n_orders):
        category = rng.choice(list(PRODUCTS))
        product = rng.choice(list(PRODUCTS[category]))
        base_price = PRODUCTS[category][product]
        unit_price = round(base_price * rng.uniform(0.9, 1.1), 2)
        units = int(rng.integers(1, 6))
        discount = float(rng.choice([0, 0, 0, 0.05, 0.10, 0.20]))
        revenue = round(units * unit_price * (1 - discount), 2)
        rows.append(
            {
                "order_id": f"ORD-{i + 1:05d}",
                "order_date": pd.Timestamp(dates[i]).date().isoformat(),
                "region": regions[i],
                "category": category,
                "product": product,
                "units": units,
                "unit_price": unit_price,
                "discount": discount,
                "revenue": revenue,
            }
        )

    return pd.DataFrame(rows).sort_values("order_date").reset_index(drop=True)


if __name__ == "__main__":
    out = Path("data")
    out.mkdir(exist_ok=True)
    df = generate()
    df.to_csv(out / "sales_data.csv", index=False)
    print(f"Wrote {len(df)} rows to {out / 'sales_data.csv'}")
