from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

import pandas as pd
import psycopg2

from pymongo import MongoClient



#Default settings for all tasks
default_args = {
    'owner' : 'venkat',
    'retries' : 1,
    'retry_delay' : timedelta(minutes=5)
}

# These are empty functions for now
# We will fill them in Day 4
def extract_postgres():
    print("Connecting to POstgresSQL..")
    
    conn = psycopg2.connect(
        host='ecommerce_postgres',
        database = 'ecommerce_db',
        user = 'venkat',
        password = 'venkat123',
        port = '5432'
    )

    query = "SELECT * FROM orders"

    order_df = pd.read_sql(query, conn)

    print("Orders extracted successfully")
    print(f"Total orders:  {len(order_df)}")
    print(order_df.head())

    conn.close()

    order_df.to_csv("/tmp/orders.csv", index=False)
    print(f"Orders extracted and saved. Total: {len(order_df)}")

def extract_mongo():
    print("Extracting customers from MongoDB...")
    print("TODO: connect to MongoDB and reading customers collection")

    client = MongoClient("mongodb://ecommerce_mongo:27017/")

    db = client["ecommerce_customers"]
    customers = db["customers"]

    customers_df = pd.DataFrame(list(customers.find({})))

    customers_df.drop(columns=["_id", "_class"], errors="ignore", inplace=True)

    customers_df.to_json("/tmp/customers.json", orient="records")

    print(f"Total customers: {len(customers_df)}")
    print(customers_df.head())

    client.close()
    

def extract_csv():
    print("Reading products CSV...")
    print("TODO: reading products.csv file")

    products_df = pd.read_csv("/opt/airflow/dags/products.csv")
    products_df.to_csv("/tmp/products.csv", index=False)
    print(f"Total Products: {len(products_df)}")

    print(products_df.head())
    print("CSV extraction completed")


def transform():
    print("Starting Transform..")
    import json


    # ── Step 1: Read all 3 files ──────────────────────────
    orders_df = pd.read_csv("/tmp/orders.csv")
    products_df = pd.read_csv("/tmp/products.csv")

    with open("/tmp/customers.json", "r") as f:
        customers_df = pd.DataFrame(json.load(f))

    print(f"Orders : {len(orders_df)} rows")
    print(f"Customers : {len(customers_df)} rows")
    print(f"Products: {len(customers_df)} rows")
    
    # ── Step 2: Fix column names ──────────────────────────
    # Spring Boot saves as camelCase, we need snake_case

    orders_df.rename(columns= {
        'orderId' : 'order_id',
        'customerId' : 'customer_id',
        'productId' : 'product_id',
        'orderDate' : 'order_date',
        'ordervalue' : 'order_value'
    }, inplace=True)

    customers_df.rename(columns={
        'customerId' : 'customer_id',
        'ageGroup' : 'age_group'
    }, inplace=True)

    # ── Step 3: Fix data types ────────────────────────────
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])

    # ── Step 4: Build dim_customer ────────────────────────
    dim_customer = customers_df[[
        'customer_id', 'name', 'city', 'state', 'age_group', 'segment',
        ]].drop_duplicates(subset='customer_id')
    
    print(f"dim_customer: {len(dim_customer)} rows")

    # ── Step 5: Build dim_product ─────────────────────────
    dim_product = products_df[[
        'product_id', 'name', 'category', 'subcategory', 'brand', 'price'
    ]].drop_duplicates(subset='product_id')

    print(f"dim_product: {len(dim_product)} rows")

    # ── Step 6: Build dim_date ────────────────────────────
    dates = orders_df['order_date'].dt.normalize().unique()
    dim_date = pd.DataFrame({'date': dates})
    dim_date['date_id'] = 'D' + (dim_date.index + 1).astype(str).str.zfill(4)
    dim_date['day'] = dim_date['date'].dt.day
    dim_date['month'] = dim_date['date'].dt.month
    dim_date['quarter'] = dim_date['date'].dt.quarter.map({1: 'Q1', 2:'Q2', 3:'Q3', 4:'Q4'})
    dim_date['year'] = dim_date['date'].dt.year
    dim_date['is_weekend'] = dim_date['date'].dt.dayofweek >=5

    print(f"dim_date: {len(dim_date)} rows")

    # ── Step 7: Build fact_orders ─────────────────────────
    # Add date_id to orders by matching order_date
    orders_df['order_date_only'] = orders_df['order_date'].dt.normalize()
    fact_orders = orders_df.merge(
        dim_date[['date_id','date']],
        left_on = 'order_date_only',
        right_on='date',
        how='left' 
    )

    fact_orders = fact_orders[[
        'order_id', 'customer_id', 'product_id', 'date_id',
        'amount', 'quantity', 'discount',
        'order_value', 'status'
        
    ]]
    
    print(f"fact_orders: {len(fact_orders)} rows")

    # ── Step 8: Save all 4 tables ─────────────────────────
    dim_customer.to_csv("/tmp/dim_customer.csv", index=False)
    dim_product.to_csv("/tmp/dim_product.csv",  index=False)
    dim_date.to_csv("/tmp/dim_date.csv",  index=False)
    fact_orders.to_csv("/tmp/fact_orders.csv", index = False)

    print("Trnsform complete! 4 tables saved to /tmp/")
    print(f" dim_customer : {len(dim_customer)} rows")
    print(f" dim_product  : {len(dim_product)} rows")
    print(f" dim_date     : {len(dim_date)} rows")
    print(f" fact_orders  : {len(fact_orders)} rows")


# ----- step to load the data
def load():
    import snowflake.connector
    import csv

    print("Connecting to snowflake")

    conn = snowflake.connector.connect(
        user = '******' ,
        password = '*******' ,
        account = '********',
        warehouse = 'COMPUTE_WH',
        database = 'ECOMMERCE_DW',
        schema = 'PUBLIC'
    )

    cursor = conn.cursor()
    print("Connected to Snowflake successfully!")

    # Helper function to load a CSV into a Snowflake table
    def load_table(table_name, file_path):
        print(f"Loading {table_name}..")

         # Step 1: Clear existing data
        cursor.execute(f"TRUNCATE TABLE {table_name}")

        # Step 2: Read CSV and insert rows
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
     
        if not rows:
            print(f"No data found in {file_path}")
            return
        
         # Step 3: Build insert statement
        columns = ', '.join(rows[0].keys())
        placeholders = ', '.join(['%s'] * len(rows[0]))
        insert_sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"

        # Step 4: Insert all rows
        data = [tuple(row.values()) for row in rows]
        cursor.executemany(insert_sql, data)

        print(f"{table_name} loaded successfully. Rows: {len(data)}")

    # Load all 4 tables
    load_table('DIM_CUSTOMER', '/tmp/dim_customer.csv')
    load_table('DIM_PRODUCT', '/tmp/dim_product.csv')
    load_table('DIM_DATE', '/tmp/dim_date.csv')
    load_table('FACT_ORDERS', '/tmp/fact_orders.csv')

    # Suspend warehouse to save credits
    cursor.execute("ALTER WAREHOUSE COMPUTE_WH SUSPEND")
    print("WAREHOUSE SUSPENDED. CREDITS SAVED!")

    cursor.close()
    conn.close()
    print("Day 6 Complete! All 4 tables loaded into Snowflake!")


#Create the DAG
with DAG(
    dag_id = 'ecommerce_etl',
    default_args = default_args,
    description = 'E-Commerce ETL Pipeline',
    schedule_interval = '0 2 * * *',
    start_date = datetime(2024,1,1),
    catchup = False,
    tags = ['ecommerce', 'etl']
) as dag:
    
    task_extract_postgres = PythonOperator(
        task_id = 'extract_postgres',
        python_callable = extract_postgres
    )

    task_extract_mongo = PythonOperator(
        task_id = 'extract_mongo' ,
        python_callable = extract_mongo
    )

    task_extract_csv = PythonOperator(
        task_id = 'extract_csv' ,
        python_callable = extract_csv
    )

    task_transform = PythonOperator(
        task_id = 'transform',
        python_callable = transform
    )

    task_load = PythonOperator(
        task_id = 'load',
        python_callable = load
    )

    #Task order: all 3 extracts run in parallel
    [task_extract_postgres, task_extract_mongo, task_extract_csv] >> task_transform >> task_load