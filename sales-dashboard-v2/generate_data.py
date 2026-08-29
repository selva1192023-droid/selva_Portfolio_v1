"""
Utility script to generate a realistic sample sales dataset (sales_data.csv).

Run:  python generate_data.py
"""

import random
from datetime import datetime, timedelta

import pandas as pd

random.seed(42)

# -------------------------------
# Configuration
# -------------------------------
NUM_ROWS = 820
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2024, 12, 31)

# Product name -> (category, unit price, (min qty, max qty))
PRODUCT_DETAILS = {
    # Electronics
    "Smartphone": ("Electronics", 24500, (1, 3)),
    "Laptop": ("Electronics", 55000, (1, 2)),
    "Headphones": ("Electronics", 3200, (1, 4)),
    "Smartwatch": ("Electronics", 9500, (1, 3)),
    "Tablet": ("Electronics", 18000, (1, 3)),
    "Bluetooth Speaker": ("Electronics", 2100, (1, 5)),
    # Stationery
    "Notebook": ("Stationery", 150, (2, 10)),
    "Pen Set": ("Stationery", 300, (1, 8)),
    "Desk Organizer": ("Stationery", 750, (1, 4)),
    "Highlighters": ("Stationery", 90, (1, 6)),
    "Stapler": ("Stationery", 450, (1, 4)),
    # Clothing
    "T-Shirt": ("Clothing", 550, (1, 5)),
    "Jeans": ("Clothing", 1500, (1, 3)),
    "Jacket": ("Clothing", 2200, (1, 2)),
    "Sweater": ("Clothing", 1300, (1, 4)),
    "Dress": ("Clothing", 1800, (1, 3)),
    # Grocery
    "Rice": ("Grocery", 140, (1, 5)),
    "Spices": ("Grocery", 95, (1, 6)),
    "Tea": ("Grocery", 210, (1, 6)),
    "Cooking Oil": ("Grocery", 160, (1, 5)),
    "Dairy Pack": ("Grocery", 120, (1, 6)),
    # Accessories
    "Backpack": ("Accessories", 1200, (1, 3)),
    "Wallet": ("Accessories", 650, (1, 4)),
    "Sunglasses": ("Accessories", 950, (1, 3)),
    "Belt": ("Accessories", 480, (1, 4)),
    "Cap": ("Accessories", 380, (1, 5)),
}

# Region -> cities.  Heavy multi-category preference per region makes the
# regional analysis feel realistic (West buys more electronics, East more
# grocery/stationery etc.)
REGIONS_CITIES = {
    "North": ["Delhi", "Jaipur", "Ludhiana", "Chandigarh"],
    "South": ["Chennai", "Bangalore", "Hyderabad", "Cochin"],
    "East": ["Kolkata", "Patna", "Bhubaneswar", "Guwahati"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
}

# Category preference per region (weighted choices -> natural diversity)
REGION_CATEGORY_PREFERENCE = {
    "North": {"Electronics": 0.30, "Clothing": 0.25, "Accessories": 0.15, "Grocery": 0.15, "Stationery": 0.15},
    "South": {"Electronics": 0.30, "Grocery": 0.20, "Clothing": 0.20, "Stationery": 0.15, "Accessories": 0.15},
    "East": {"Grocery": 0.30, "Stationery": 0.20, "Clothing": 0.20, "Electronics": 0.15, "Accessories": 0.15},
    "West": {"Electronics": 0.35, "Clothing": 0.20, "Accessories": 0.15, "Grocery": 0.15, "Stationery": 0.15},
}

PAYMENT_METHODS = ["Cash", "Card", "UPI", "Online"]
PAYMENT_WEIGHTS = [0.20, 0.25, 0.40, 0.15]

CUSTOMER_TYPES = ["New", "Returning"]
CUSTOMER_WEIGHTS = [0.45, 0.55]

# Build product lookup structures once
products_by_category = {}
for product, (category, _, _) in PRODUCT_DETAILS.items():
    products_by_category.setdefault(category, []).append(product)


def random_date(start, end):
    """Return a random date between start and end (datetime objects)."""
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def pick_weighted_category(weights):
    """Pick a category based on its weight (0..1 sum = 1)."""
    categories = list(weights.keys())
    return random.choices(categories, weights=list(weights.values()), k=1)[0]


def generate_sales_data(num_rows):
    """Create a list of individual sales records."""
    rows = []
    regions = list(REGIONS_CITIES.keys())

    for i in range(1, num_rows + 1):
        region = random.choice(regions)

        # Pick a category preferred by this region, then a product in it
        category = pick_weighted_category(REGION_CATEGORY_PREFERENCE[region])
        product = random.choice(products_by_category[category])
        category, price, (qty_min, qty_max) = PRODUCT_DETAILS[product]

        city = random.choice(REGIONS_CITIES[region])
        customer_type = random.choices(CUSTOMER_TYPES, weights=CUSTOMER_WEIGHTS, k=1)[0]
        payment_method = random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS, k=1)[0]

        quantity = random.randint(qty_min, qty_max)
        revenue = quantity * price
        date = random_date(START_DATE, END_DATE)

        rows.append(
            {
                "Order_ID": f"ORD{i:05d}",
                "Date": date.strftime("%Y-%m-%d"),
                "Product": product,
                "Category": category,
                "Quantity": quantity,
                "Unit_Price": price,
                "Revenue": revenue,
                "Region": region,
                "City": city,
                "Customer_Type": customer_type,
                "Payment_Method": payment_method,
            }
        )

    return pd.DataFrame(rows)


def main():
    df = generate_sales_data(NUM_ROWS)
    # Sort by date for a tidy file
    df = df.sort_values("Date").reset_index(drop=True)
    df.to_csv("sales_data.csv", index=False)
    print(f"Generated {len(df)} rows -> sales_data.csv")


if __name__ == "__main__":
    main()