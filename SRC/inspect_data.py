import pandas as pd
from pathlib import Path

DATA_DIR = Path("Data/Raw")

files = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_products_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "product_category_name_translation.csv"
]

for filename in files:

    df = pd.read_csv(DATA_DIR / filename)

    print("\n" + "=" * 70)
    print(f"TABLE: {filename}")
    print("=" * 70)

    print(f"Shape: {df.shape}")

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum()[df.isnull().sum() > 0])

    print("\nDuplicate rows:", df.duplicated().sum())

    print("\nSample records:")
    print(df.head(3).to_string(index=False))