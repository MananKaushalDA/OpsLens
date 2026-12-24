
# OpsLens — System Architecture

## 1. Overview

OpsLens is an operations intelligence platform designed to transform historical e-commerce marketplace data into structured business intelligence and AI-assisted operational insights.

The system follows a modular architecture in which data ingestion, transformation, storage, analytics, visualization, and AI-assisted interpretation are handled by distinct components.

The architecture is designed to support maintainability, analytical reliability, and future extensibility.

---

## 2. High-Level Architecture

```text
              RAW MARKETPLACE DATA
                       |
                       v
             DATA INGESTION LAYER
                       |
                       v
            DATA CLEANING & ETL
             (Python / Pandas)
                       |
                       v
             RELATIONAL DATABASE
                 (SQL)
                       |
                       v
              ANALYTICS ENGINE
          (Python + Analytical SQL)
                       |
              +--------+--------+
              |                 |
              v                 v
        KPI VALIDATION     SQL INVESTIGATIONS
              |                 |
              +--------+--------+
                       |
                       v
              ANALYTICS OUTPUTS
                       |
              +--------+--------+
              |                 |
              v                 v
        BI DASHBOARD      GEMINI AI LAYER
              |                 |
              |          Evidence-grounded
              |             explanations
              |                 |
              +--------+--------+
                       |
                       v
              OPERATIONS INSIGHTS
```

---

## 3. Architectural Components

### 3.1 Data Source Layer

**Purpose:** Supply the historical marketplace data required for operational analysis.

The initial implementation will use a publicly available e-commerce dataset.

Potential data entities include:

- Orders
- Customers
- Sellers
- Products
- Payments
- Order items
- Reviews
- Geographical locations

The selected dataset will determine the final schema and available analytical dimensions.

**Responsibilities:**

- Identify source files and their formats.
- Understand relationships between datasets.
- Inspect data quality and completeness.
- Document available fields and limitations.

### 3.2 Data Ingestion Layer

**Technology:** Python

**Purpose:** Load raw source data into the processing pipeline.

**Responsibilities:**

- Read structured source files.
- Handle file paths and configuration.
- Inspect column names and data types.
- Identify missing or malformed records.
- Maintain a reproducible ingestion workflow.

The ingestion process should be modular so that additional datasets can be incorporated later.

### 3.3 Data Cleaning and Transformation Layer

**Technology:** Python, Pandas, NumPy

**Purpose:** Prepare raw data for reliable analytical use.

**Responsibilities:**

- Handle missing values.
- Remove or investigate duplicate records.
- Standardize data types and formats.
- Validate identifiers and relationships.
- Parse and standardize date-time fields.
- Check for inconsistent or invalid values.
- Generate clean datasets for database loading.

Data quality checks will be documented rather than silently discarding questionable records.

### 3.4 Database Layer

**Technology:** Relational SQL database (final engine to be selected).

**Purpose:** Store structured marketplace data and provide a consistent foundation for analytical queries.

**Responsibilities:**

- Define relational tables.
- Establish primary and foreign key relationships where appropriate.
- Maintain data integrity.
- Support analytical queries.
- Organize reusable views where useful.
- Evaluate indexing for frequently queried fields.

The database schema will be finalized after inspecting the selected dataset.

### 3.5 Analytics Engine

**Technology:** SQL and Python.

**Purpose:** Convert structured marketplace data into measurable business performance indicators and operational investigations.

**Core analytical areas:**

1. Order performance
2. Delivery performance
3. Seller performance
4. Regional performance
5. Cancellation analysis
6. Customer satisfaction
7. Time-based operational trends

**Analytical capabilities:**

- KPI calculation and validation.
- Aggregations and segmentation.
- CTEs and window functions.
- Trend analysis.
- Comparative analysis.
- Identification of unusual patterns.
- Investigation of operational bottlenecks.

Business logic will be implemented independently of the presentation layer wherever practical.

### 3.6 KPI Validation Layer

**Purpose:** Ensure that business metrics are consistent, reproducible, and analytically meaningful.

**Responsibilities:**

- Define KPI formulas and denominators.
- Validate SQL outputs against independent calculations where appropriate.
- Check aggregation logic.
- Handle missing and excluded records consistently.
- Document assumptions and edge cases.

Examples of potential KPIs:

| KPI | Description |
|---|---|
| Order Volume | Number of qualifying orders |
| Cancellation Rate | Cancelled orders relative to the defined order population |
| Late Delivery Rate | Orders delivered later than their estimated delivery date |
| Average Delivery Time | Average elapsed time between defined order events |
| Average Review Score | Mean available customer review score |
| Seller Performance | Operational metrics grouped by seller |

Final KPI definitions will depend on the source data and documented business rules.

### 3.7 Business Intelligence Layer

**Proposed Technology:** Streamlit with Plotly.

**Purpose:** Present analytical findings through an interactive interface.

**Potential dashboard modules:**

- Executive Overview
- Order Analytics
- Delivery Performance
- Seller Analytics
- Regional Analytics
- Customer Experience

**Interface capabilities:**

- KPI cards.
- Interactive charts.
- Date and category filters.
- Comparative tables.
- Drill-down analysis.
- Operational performance summaries.

The dashboard should present validated analytical outputs rather than independently recalculating business metrics.

### 3.8 AI Intelligence Layer

**Technology:** Google Gemini API.

**Purpose:** Make analytical findings easier to explore, interpret, and communicate.

Gemini will operate as an interpretation and interaction layer above the analytical engine.

**Proposed capabilities:**

- Natural-language questions about operational performance.
- Explanations of calculated KPIs.
- Summaries of analytical investigations.
- Evidence-backed identification of relevant business patterns.
- Structured recommendations for further investigation.

**Grounding approach:**

1. Obtain data from validated analytics outputs.
2. Prepare relevant metrics and supporting evidence.
3. Provide the evidence and question as context to Gemini.
4. Generate a structured explanation.
5. Validate the response structure before displaying it.

Where applicable, controlled function or tool calling may be introduced to allow the AI layer to access approved analytical functions.

Gemini must not invent database results, numerical findings, or unsupported business conclusions.

### 3.9 Application Layer

**Proposed Technology:** Streamlit.

**Purpose:** Provide a unified interface connecting the analytics engine, dashboards, and AI functionality.

**Responsibilities:**

- Display operational metrics.
- Accept user-selected filters.
- Present analytical investigations.
- Facilitate AI-assisted exploration.
- Handle application errors.
- Manage configuration and user-facing outputs.

The application will be modular to keep business logic separate from interface code.

---

## 4. Proposed Repository Structure

```text
OpsLens/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│   ├── problem_definition.md
│   └── architecture.md
│
├── notebooks/
│
├── reports/
│
├── sql/
│
├── src/
│   └── opslens/
│       └── __init__.py
│
├── tests/
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

The final structure may evolve as implementation requirements become clearer.

---

## 5. Data Flow

The intended end-to-end workflow is:

1. Collect raw marketplace data.
2. Ingest source files using Python.
3. Perform cleaning and validation.
4. Transform data into database-compatible structures.
5. Load structured records into the relational database.
6. Execute SQL investigations and calculate business KPIs.
7. Validate analytical outputs.
8. Supply results to the dashboard and AI layer.
9. Present business findings through the application.

The workflow should be reproducible and designed to make failures identifiable at each stage.

---

## 6. Reliability and Testing Strategy

Testing will be applied across individual components and the integrated application.

**Data pipeline testing**
- Schema validation.
- Missing-value checks.
- Duplicate detection.
- Transformation validation.

**Database testing**
- Relationship integrity.
- Query correctness.
- Aggregation validation.

**Analytics testing**
- KPI formula validation.
- Edge-case handling.
- Consistency across analytical implementations.

**AI testing**
- Structured response validation.
- Grounding against supplied evidence.
- Handling of insufficient information.
- Prevention of unsupported numerical claims.

**Application testing**
- Component-level checks.
- Error handling.
- Integration testing.
- End-to-end workflow validation.

---

## 7. Security and Configuration

Sensitive configuration will be managed through environment variables.

Examples include:

- Gemini API credentials.
- Database connection settings.
- Application configuration.

Secrets will not be committed to GitHub.

The project will use an `.env.example` file to document required configuration variables without exposing actual credentials.

---

## 8. Deployment Strategy

The application is intended to be deployed as an accessible web application.

The deployment workflow will include:

- Dependency management.
- Environment configuration.
- Secure API credential handling.
- Database connectivity.
- Application testing.
- Deployment verification.

The final hosting and database infrastructure will be selected based on application requirements and available deployment options.

---

## 9. Design Principles

OpsLens will follow these architectural principles:

1. **Modularity:** Components should have clearly defined responsibilities.
2. **Reproducibility:** Data processing and analytical results should be reproducible.
3. **Data Integrity:** Business metrics must be supported by validated data.
4. **Separation of Concerns:** Data processing, analytics, AI interpretation, and presentation should remain distinguishable.
5. **AI Grounding:** AI-generated explanations must rely on actual analytical evidence.
6. **Extensibility:** The architecture should support additional datasets and capabilities.
7. **Maintainability:** Code should be organized, documented, and testable.

---

## 10. Future Extensions

Potential extensions beyond the initial MVP include:

- Automated anomaly detection.
- Scheduled data ingestion.
- Advanced operational forecasting.
- More sophisticated analytical investigations.
- Retrieval-Augmented Generation (RAG).
- Controlled operational workflow integrations.
- Expanded AI-assisted reporting.

These extensions will be considered separately from the initial implementation scope.

---

## 11. Architectural Status

This document describes the proposed architecture, not a claim that every component has already been implemented.

Technology selections, database schema, processing workflows, and AI capabilities will be refined and documented as development progresses.

The final architecture documentation will reflect the actual implemented system, its dependencies, design decisions, and known limitations.
