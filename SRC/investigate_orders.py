
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

# Define the path to the folder containing our raw CSV files.
# Path() makes file paths work across different operating systems.
DATA_DIR = Path("Data") / "Raw"

# Load the orders CSV into a Pandas DataFrame.
# read_csv() already returns a DataFrame, so no need for pd.DataFrame().
orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")


# --------------------------------------------------
# 2. ORDER STATUS FREQUENCY DISTRIBUTION
# --------------------------------------------------

# value_counts() counts how many times each order status occurs.
# This gives us an overview of the distribution of order statuses.
freq_dist = orders["order_status"].value_counts()
print("\nORDER STATUS DISTRIBUTION")
print(freq_dist)


# --------------------------------------------------
# 3. IDENTIFY MISSING CUSTOMER DELIVERY DATES
# --------------------------------------------------

# isna() returns True wherever the customer delivery date is missing.
# This creates a Boolean mask that we can use to filter rows.
missing_delivery_mask = orders["order_delivered_customer_date"].isna()

# Apply the mask to get only orders with missing customer delivery dates,
# then count the different statuses among those orders.
print("\nSTATUS DISTRIBUTION OF ORDERS WITH MISSING DELIVERY DATES")
print(orders[missing_delivery_mask]["order_status"].value_counts())


# --------------------------------------------------
# 4. INVESTIGATE DELIVERED ORDERS WITH MISSING DATES
# --------------------------------------------------

# Combine two conditions:
# (1) Customer delivery date is missing.
# (2) Order status is marked as delivered.
# & means BOTH conditions must be True.
delivered_missing = orders[
    missing_delivery_mask & (orders["order_status"] == "delivered")
]

# Specify only the columns relevant to our timestamp investigation.
columns_to_check = [
    "order_id",
    "order_status",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

# Display the selected columns for the 8 anomalous orders.
print("\nDELIVERED ORDERS WITH MISSING CUSTOMER DELIVERY DATES")
print(delivered_missing[columns_to_check].to_string(index=False))


# --------------------------------------------------
# 5. INVESTIGATE CANCELLED ORDERS WITH DELIVERY DATES
# --------------------------------------------------

# notna() returns True when the customer delivery date EXISTS.
# Combine this with the condition that order status is cancelled.
# The result is a Boolean mask, not a DataFrame yet.

canceled_mask = (
    (orders["order_status"] == "canceled") &
    (orders["order_delivered_customer_date"].notna())
)

# Apply the Boolean mask to the original DataFrame.
# This gives us the actual cancelled orders with delivery timestamps.
canceled_with_delivery = orders[canceled_mask]

# Display how many records we found and inspect their timestamps.
print("\nCANCELLED ORDERS WITH CUSTOMER DELIVERY DATES")
print("Number of records:", len(canceled_with_delivery))
print(canceled_with_delivery[columns_to_check].to_string(index=False))

timestamp_columns = [ 'order_purchase_timestamp',
'order_approved_at',
'order_delivered_carrier_date',
'order_delivered_customer_date',
'order_estimated_delivery_date'
]

for col in timestamp_columns:
    orders[col] = pd.to_datetime(orders[col])
# Verify that all five columns have been converted to datetime.
print(orders[timestamp_columns].dtypes)

# Verify that conversion did not change the missing-value counts.
print(orders[timestamp_columns].isna().sum())

# --------------------------------------------------
# 6. Timestamp Consistency Check
# -------------------------------------------------- 
# TO check whether order purchase timestamp < order apporved at timestamp < carrier handover timestamp < customer delivery timestamp

approval_before_purchase_mask = (
    (orders['order_approved_at'] < orders['order_purchase_timestamp']) & 
    (
        (orders['order_approved_at'].notna()) & (orders['order_purchase_timestamp'].notna())
    
    )
)

invalid_approval = orders[approval_before_purchase_mask]
print("INVALID RECORDS: " ,len(invalid_approval))

#INVALID RECORDS:  0

#================================================================================
carrier_before_approval_mask = (
    (orders['order_delivered_carrier_date'] < orders['order_approved_at']) &
    (orders['order_delivered_carrier_date'].notna()) &
    (orders['order_approved_at'].notna())
)

invalid_carrier_sequence = orders[carrier_before_approval_mask]

print("INVALID RECORDS:", len(invalid_carrier_sequence))
# INVALID RECORDS: 1359
# This is 1.37% of total orders, we need to find affected orders

print(invalid_carrier_sequence['order_status'].value_counts())
# delivered    1350
# shipped         9
# Inspecting first 10 records
print(invalid_carrier_sequence[[
    'order_id',
    'order_status',
    'order_approved_at',
    'order_delivered_carrier_date'

]].head(10).to_string(index=False))

approval_lag_hours = ( 
    invalid_carrier_sequence['order_approved_at'] - invalid_carrier_sequence['order_delivered_carrier_date']
)
approval_lag_hours = approval_lag_hours.dt.total_seconds() / 3600
print(approval_lag_hours.describe())

max_gap_index = approval_lag_hours.idxmax()
columns_needed = ['order_id',
'order_status',
'order_purchase_timestamp', 'order_approved_at',
'order_delivered_carrier_date']
print(orders.loc[max_gap_index,columns_needed])
#The recorded carrier handover is approximately 171 days before the order was even purchased.
# That's not a normal approval delay. It's a serious timestamp inconsistency.

#====================================================================================================================
carrier_before_purchase_mask = (
    (orders['order_delivered_carrier_date'] < orders['order_purchase_timestamp']) &
    (orders['order_delivered_carrier_date'].notna()) &
    (orders['order_purchase_timestamp'].notna())
)

carrier_before_purchase = orders[carrier_before_purchase_mask]

print("INVALID RECORDS:", len(carrier_before_purchase))
print(carrier_before_purchase['order_status'].value_counts())

print(
    "Missing approval timestamps:",
    carrier_before_purchase['order_approved_at'].isna().sum()
)


# Check whether customer delivery was recorded before carrier handover.


delivery_before_carrier_mask = (
    (orders['order_delivered_customer_date'] < orders['order_delivered_carrier_date']) &
    (orders['order_delivered_customer_date'].notna()) &
    (orders['order_delivered_carrier_date'].notna())
)

# Retrieve the records violating the expected chronological sequence.
delivery_before_carrier = orders[delivery_before_carrier_mask]

# Summarise the anomalies by count and order status.
print("\nCUSTOMER DELIVERY BEFORE CARRIER HANDOVER")
print("INVALID RECORDS:", len(delivery_before_carrier))
print(delivery_before_carrier['order_status'].value_counts())

# Inspect a sample of the identified records.
print(delivery_before_carrier[[
    'order_id',
    'order_status',
    'order_delivered_carrier_date',
    'order_delivered_customer_date'
]].head(10).to_string(index=False))