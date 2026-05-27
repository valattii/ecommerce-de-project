# E-Commerce Data Engineering Pipeline

An end-to-end Data Engineering project that builds a complete ETL pipeline 
from data generation to cloud analytics dashboard.

---

## Architecture

Spring Boot API
├── PostgreSQL  → 1000 Orders
├── MongoDB     → 200 Customer Profiles
└── CSV File    → 20 Products

Apache Airflow (Nightly at 2AM)
├── extract_postgres  ──┐
├── extract_mongo     ──┼──► transform ──► load
└── extract_csv       ──┘

Snowflake (Cloud Data Warehouse)
├── fact_orders    (1000 rows)
├── dim_customer   (200 rows)
├── dim_product    (20 rows)
└── dim_date       (~90 rows)

Power BI (3 Dashboards)
├── Sales by City
├── Revenue by Category
└── Monthly Revenue Trend

---

## Tech Stack

| Layer | Technology |
|---|---|
| Data Source | Spring Boot 3.2.5, Java 21 |
| Databases | PostgreSQL 15, MongoDB 6 |
| Orchestration | Apache Airflow 2.8.1 |
| Transform | Python 3.8, Pandas |
| Data Warehouse | Snowflake |
| Visualization | Power BI Desktop |
| Infrastructure | Docker, Docker Compose |

---

## Project Structure
ecommerce-de-project/
├── README.md
├── springboot-source/     → Spring Boot data generator
├── airflow/
│   ├── dags/
│   │   ├── ecommerce_etl.py   → Main ETL DAG
│   │   └── products.csv       → Product catalog
│   └── docker-compose.yml     → Airflow setup
├── snowflake/
│   └── create_tables.sql      → Snowflake table scripts
└── powerbi/
└── ecommerce_dashboard.pbix

---

## How to Run

### Prerequisites
- Docker Desktop
- Java 21
- Python 3.8+
- Snowflake account (free trial)
- Power BI Desktop

### Step 1 — Start Data Source

```bash
cd springboot-source
docker-compose up -d
```

Run Spring Boot app → then hit:
POST http://localhost:8080/api/orders/seed-customers?count=200
POST http://localhost:8080/api/orders/generate?count=1000

### Step 2 — Start Airflow

```bash
cd airflow
docker-compose up airflow-init
docker-compose up -d airflow-webserver airflow-scheduler
```

Open http://localhost:8081 → login admin/admin123

### Step 3 — Setup Snowflake

Run `snowflake/create_tables.sql` in Snowflake worksheet.

Set environment variables:
```bash
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_ACCOUNT=your_account.ap-southeast-1.aws
```

### Step 4 — Trigger Pipeline

In Airflow UI → unpause `ecommerce_etl` DAG → click Trigger

### Step 5 — View Dashboards

Open `powerbi/ecommerce_dashboard.pbix` in Power BI Desktop

---

## Pipeline DAG
extract_postgres ──┐
extract_mongo    ──┼──► transform ──► load
extract_csv      ──┘

- All 3 extract tasks run in parallel
- Transform runs after all extracts complete
- Load pushes 4 tables to Snowflake
- Scheduled nightly at 2AM UTC

---

## Data Model — Star Schema
            dim_customer
            (WHO bought)
                 │
dim_product ──── fact_orders ──── dim_date
(WHAT bought)   (the EVENT)      (WHEN)

### Tables
- **fact_orders** — 1 row per order (order_id, customer_id, product_id, date_id, amount, quantity, discount, order_value, status)
- **dim_customer** — customer profiles (customer_id, name, city, state, age_group, segment)
- **dim_product** — product catalog (product_id, name, category, subcategory, brand, price)
- **dim_date** — date breakdowns (date_id, date, day, month, quarter, year, is_weekend)

---

## Key Learnings

- Built automated multi-source ETL pipeline unifying PostgreSQL, MongoDB and CSV
- Designed star schema enabling cross-source analytics with simple SQL joins
- Orchestrated nightly pipeline with Apache Airflow with retry logic
- Loaded data to Snowflake cloud data warehouse
- Built interactive Power BI dashboards connected to Snowflake

---

## CV Bullets

- Built end-to-end Data Engineering pipeline using Spring Boot, Apache Airflow, Snowflake and Power BI
- Designed star schema (1 fact + 3 dimension tables) enabling cross-source analytics across 1000+ daily orders
- Orchestrated automated nightly ETL with Apache Airflow extracting from PostgreSQL, MongoDB and CSV
- Loaded transformed data to Snowflake cloud data warehouse and built 3 Power BI dashboards

---

## Author

Venkat | Data Engineering Learner | Bangalore