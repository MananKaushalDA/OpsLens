import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------
DATA_DIR = Path("Data") / "Raw"
order_items = pd.read_csv(DATA_DIR/"olist_order_items_dataset.csv")
orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")
customers = pd.read_csv(DATA_DIR / "olist_customers_dataset.csv")
sellers = pd.read_csv(DATA_DIR / "olist_sellers_dataset.csv")
products = pd.read_csv(DATA_DIR / "olist_products_dataset.csv")
payments = pd.read_csv(DATA_DIR / 'olist_order_payments_dataset.csv')
reviews = pd.read_csv(DATA_DIR / 'olist_order_reviews_dataset.csv')
category_translation = pd.read_csv(DATA_DIR / 'product_category_name_translation.csv')

# --------------------------------------------------
# 2. PRIMARY KEY VALIDATION
# --------------------------------------------------

order_id_keycheck = orders['order_id'].duplicated().sum()
customer_id_keycheck = customers['customer_id'].duplicated().sum()
seller_id_keycheck = sellers['seller_id'].duplicated().sum()
product_id_keycheck = products['product_id'].duplicated().sum()

print(f'order_id_duplicates: {order_id_keycheck}\n'
      f'customer_id_duplicates: {customer_id_keycheck}\n'
      f'seller_id_duplicates: {seller_id_keycheck}\n'
      f'product_id_duplicates: {product_id_keycheck}\n')

# order_id_duplicates: 0
# customer_id_duplicates: 0
# seller_id_duplicates: 0
# product_id_duplicates: 0

# --------------------------------------------------
# 3. FOREIGN KEY VALIDATION
# --------------------------------------------------

cid_not_in_customers = (~orders['customer_id'].isin(customers['customer_id'])).sum()
oid_not_in_orders =(~order_items['order_id'].isin(orders['order_id'])).sum()
pid_not_in_products = (~order_items['product_id'].isin(products['product_id'])).sum()
sid_not_in_sellers = (~order_items['seller_id'].isin(sellers['seller_id'])).sum()

print(
    f'customer_id values in orders not exist customers: {cid_not_in_customers}\n'
    f'order_id values in order_items not in orders: {oid_not_in_orders}\n'
    f'product_id values in order_items not in products: {pid_not_in_products}\n'
    f'seller_id values in order_items not in sellers: {sid_not_in_sellers}\n'
)

# customer_id values in orders not exist customers: 0
# order_id values in order_items not in orders: 0
# product_id values in order_items not in products: 0
# seller_id values in order_items not in sellers: 0   

# --------------------------------------------------
# 4. MISSING VALUES
# --------------------------------------------------

missing_order_items = order_items.isnull().sum()
missing_orders = orders.isnull().sum()
missing_products = products.isnull().sum()
missing_sellers = sellers.isnull().sum()

print(
    f'missing summary of order_items: {missing_order_items}\n'
    f'missing summary of orders: {missing_orders}\n'
    f'missing summary of products: {missing_products}\n'
    f'missing summary of sellers: {missing_sellers}\n'
)

# Check whether all four descriptive attributes are missing together
product_info_cols = [
    'product_category_name',
    'product_name_lenght',
    'product_description_lenght',
    'product_photos_qty'
]

print(products[product_info_cols].isnull().all(axis=1).sum())

# Check whether all four physical attributes are missing together
physical_cols = [
    'product_weight_g',
    'product_length_cm',
    'product_height_cm',
    'product_width_cm'
]

print(products[physical_cols].isnull().all(axis=1).sum())

#identify the two affected products

affected_products= products.loc[
    products[physical_cols].isnull().all(axis=1),
    ['product_id'] + physical_cols
]

print(f'Affected Products: {affected_products}')

# Affected Products:                              product_id  product_weight_g  product_length_cm  product_height_cm  product_width_cm
# 8578   09ff539a621711667c43eba6a3bd8466               NaN                NaN                NaN               NaN
# 18851  5eb564652db742ff8f28759cd8d2652a               NaN                NaN                NaN               NaN


# Combine the currently loaded datasets into a dictionary
tables = {
    'orders': orders,
    'order_items': order_items,
    'customers': customers,
    'products': products,
    'sellers': sellers,
    'payments': payments,
    'reviews': reviews,
    'category_translation': category_translation
}

# Generate one consolidated data-type report
dtype_summary = pd.concat(
    {name: df.dtypes.astype(str) for name, df in tables.items()},
    axis=1
)

print(dtype_summary.fillna('-'))

#dtype conversion
timestamp_columns = [
    'order_purchase_timestamp',
    'order_approved_at',
    'order_delivered_carrier_date',
    'order_delivered_customer_date',
    'order_estimated_delivery_date'
]

for col in timestamp_columns:
    orders[col] = pd.to_datetime(orders[col])

print(orders[timestamp_columns].head())
print(orders[timestamp_columns].dtypes)

order_items['shipping_limit_date'] = pd.to_datetime(
    order_items['shipping_limit_date']
)

print(order_items['shipping_limit_date'].head())
print(order_items['shipping_limit_date'].dtype)

print(customers['customer_zip_code_prefix'].astype(str).str.len().value_counts())
print(sellers['seller_zip_code_prefix'].astype(str).str.len().value_counts())

# customer_zip_code_prefix
# 5    75446
# 4    23995
# Name: count, dtype: int64
# seller_zip_code_prefix
# 5    2068
# 4    1027


#Brazilian postal-code prefixes should have five digits fix

customers['customer_zip_code_prefix'] = (
    customers['customer_zip_code_prefix'].astype('string').str.zfill(5)
)

sellers['seller_zip_code_prefix'] = (
    sellers['seller_zip_code_prefix'].astype('string').str.zfill(5)
)

print(customers['customer_zip_code_prefix'].str.len().value_counts())
print(sellers['seller_zip_code_prefix'].str.len().value_counts())

#datatype conversion

product_count_cols = [
    'product_name_lenght',
    'product_description_lenght',
    'product_photos_qty'
]

products[product_count_cols] = products[product_count_cols].astype('Int64')

print(products[product_count_cols].dtypes)
print(products[product_count_cols].isnull().sum())

#Inspecting other datesets

print(payments.dtypes)
print(reviews.dtypes)
print(category_translation.dtypes)


review_date_cols = [
    'review_creation_date',
    'review_answer_timestamp'
]

for col in review_date_cols:
    reviews[col] = pd.to_datetime(reviews[col])

print(reviews[review_date_cols].dtypes)

# Missing-value report
for name, df in tables.items():

    missing = df.isnull().sum()
    missing = missing[missing > 0]

    print(f'\n--- {name} ---')

    if missing.empty:
        print('No missing values')
    else:
        print(missing)  

# DUPLICATE COMPOSITE KEYS 

print(f"Duplicate order_items composite keys: {order_items.duplicated(subset=['order_id', 'order_item_id']).sum()}")

print(f"Duplicate payments composite keys: {payments.duplicated(subset=['order_id', 'payment_sequential']).sum()}")

print(f"Duplicate review IDs: {reviews['review_id'].duplicated().sum()}")

print(f"Duplicate category names: {category_translation['product_category_name'].duplicated().sum()}")

# Duplicate order_items composite keys: 0
# Duplicate payments composite keys: 0
# Duplicate review IDs: 814
# Duplicate category names: 0

# Investigating 814 duplicate review ids

duplicate_reviews = reviews[reviews['review_id'].duplicated(keep=False)].sort_values('review_id')
print(duplicate_reviews.head())

#  How many duplicate groups exist?
print('Duplicate review ID groups:',duplicate_reviews['review_id'].nunique())

# How many rows are involved?
print('Rows involved:',len(duplicate_reviews))

# Are any complete rows identical?
print('Exact duplicate rows:',reviews.duplicated().sum())

#  How many different orders are associated with each review ID?
print(duplicate_reviews.groupby('review_id')['order_id'].nunique().value_counts().sort_index())

review_variation = duplicate_reviews.groupby('review_id').nunique(dropna=False)
print(review_variation.head())

variation_flags = review_variation.gt(1)

print(
    variation_flags.sum()
    .sort_values(ascending=False)
)

review_comparison = duplicate_reviews.drop(columns=['order_id'])

print(review_comparison.duplicated().sum())