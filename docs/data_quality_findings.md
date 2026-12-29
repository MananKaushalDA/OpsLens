
# OpsLens — Data Quality Investigation

## 1. Objective

The objective of this investigation is to assess the quality and consistency of the raw Olist e-commerce datasets before building the ETL pipeline.

The investigation focuses on:
- Missing values
- Duplicate records
- Order status inconsistencies
- Timestamp consistency
- Identifying records requiring further investigation

## 2. Initial Dataset Profiling

Eight raw datasets were inspected.

| Dataset | Records | Initial Observations |
|---|---:|---|
| Orders | 99,441 | Missing approval and delivery timestamps |
| Order Items | 112,650 | No missing values |
| Customers | 99,441 | No missing values |
| Sellers | 3,095 | No missing values |
| Products | 32,951 | Missing category and product attributes |
| Payments | 103,886 | No missing values |
| Reviews | 99,224 | Missing review comments |
| Category Translation | 71 | No missing values |

No complete duplicate rows were identified during initial profiling.

Note: Full-row duplicate checks do not establish primary-key uniqueness. Dedicated key validation is pending.

## 3. Missing Value Analysis

### 3.1 Orders Dataset

| Column | Missing Values |
|---|---:|
| order_approved_at | 160 |
| order_delivered_carrier_date | 1,783 |
| order_delivered_customer_date | 2,965 |

### 3.2 Other Datasets

**Products:**
- 610 missing values each in product category, name length, description length and photo quantity.
- 2 missing values each in product weight and physical dimensions.

**Reviews:**
- 87,656 missing review titles.
- 58,247 missing review messages.

Review text fields are optional and should not automatically be treated as invalid records.

## 4. Order Status Analysis

Total orders: 99,441.

| Order Status | Count |
|---|---:|
| Delivered | 96,478 |
| Shipped | 1,107 |
| Canceled | 625 |
| Unavailable | 609 |
| Invoiced | 314 |
| Processing | 301 |
| Created | 5 |
| Approved | 2 |

### 4.1 Missing Customer Delivery Timestamps by Status

A total of 2,965 orders have missing customer delivery timestamps.

| Order Status | Missing Timestamps |
|---|---:|
| Shipped | 1,107 |
| Canceled | 619 |
| Unavailable | 609 |
| Invoiced | 314 |
| Processing | 301 |
| Delivered | 8 |
| Created | 5 |
| Approved | 2 |

### 4.2 Status–Timestamp Inconsistencies

**Delivered orders with missing customer delivery dates:**
- 8 records identified.
- All 8 have approval timestamps.
- 7 have carrier handover timestamps.
- 1 is missing both carrier handover and customer delivery timestamps.

**Canceled orders with recorded customer delivery dates:**
- 6 records identified.
- All 6 have approval, carrier and customer delivery timestamps.
- All six timestamps follow the expected purchase-to-delivery sequence.
- Five recorded deliveries occurred before the estimated delivery date; one occurred after it.

These records have conflicting status and timestamp information and require further investigation.

## 5. Timestamp Conversion

The five order timestamp columns were converted using `pd.to_datetime()`.

Columns converted:
- order_purchase_timestamp
- order_approved_at
- order_delivered_carrier_date
- order_delivered_customer_date
- order_estimated_delivery_date

All five columns now have datetime data types.

Missing-value counts remained unchanged after conversion.

## 6. Chronological Consistency Checks

Expected business sequence:

Purchase → Approval → Carrier Handover → Customer Delivery

The following validations were performed.

| Validation Rule | Flagged Records |
|---|---:|
| Approval before purchase | 0 |
| Carrier handover before approval | 1,359 |
| Carrier handover before purchase | 166 |
| Customer delivery before carrier handover | 23 |

All comparisons were performed only where both relevant timestamps were present.

### 6.1 Carrier Handover Before Approval

1,359 records were identified:
- 1,350 delivered orders.
- 9 shipped orders.

The time difference between approval and carrier handover was calculated.

| Metric | Result |
|---|---:|
| Mean | 24.75 hours |
| Median | 17.17 hours |
| Minimum | 0.0058 hours |
| Maximum | 4,109.26 hours |

The maximum gap was approximately 171 days and 5 hours.

The record responsible had:
- Order status: delivered.
- Purchase timestamp: 16 July 2018.
- Approval timestamp: 16 July 2018.
- Carrier timestamp: 26 January 2018.

This indicates a significant chronological inconsistency.

### 6.2 Carrier Handover Before Purchase

166 records were identified:
- 165 delivered orders.
- 1 shipped order.

All 166 had approval timestamps.

These 166 records are a subset of the 1,359 carrier-before-approval anomalies and must not be counted separately when calculating unique problematic orders.

### 6.3 Customer Delivery Before Carrier Handover

23 records were identified.

All 23 were marked as delivered.

These records violate the expected delivery sequence and require investigation.

## 7. Preliminary Data Handling Principles

The following are proposed principles, not yet implemented cleaning operations.

1. Preserve raw datasets without modification.
2. Do not automatically delete records containing missing timestamps.
3. Retain legitimate missing values where the order lifecycle explains their absence.
4. Flag status–timestamp inconsistencies for investigation.
5. Flag chronological inconsistencies instead of silently modifying timestamps.
6. Do not automatically change order statuses based on timestamp values.
7. Maintain a separate processed-data layer for cleaning and transformation.

## 8. Pending Investigations

- Primary-key uniqueness validation across all datasets.
- Composite-key validation for order items and payments.
- Referential integrity checks between related datasets.
- Further investigation of missing product attributes.
- Numeric and categorical value validation.
- Finalisation of data-cleaning rules.

## 9. Current Status

Initial dataset profiling and order timestamp investigation have been completed.

Primary-key validation, referential integrity analysis and final cleaning decisions remain pending.

The findings from this investigation will guide the implementation of the OpsLens ETL pipeline.
