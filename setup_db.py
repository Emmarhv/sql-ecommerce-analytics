import duckdb
import random
from faker import Faker
from datetime import datetime, timedelta

# Initialize Faker and DuckDB
fake = Faker()
db_path = 'ecommerce.duckdb'
sql_mock_file = 'sql/02_mock_data.sql'

print("Initializing Database and generating mock data...")

# Connect to DuckDB (creates the file if it doesn't exist)
con = duckdb.connect(db_path)

# 1. Read and execute the schema definition
with open('sql/01_schema.sql', 'r') as f:
    schema_sql = f.read()
    con.execute(schema_sql)

print("Schema created successfully.")

# 2. Generate Mock Data Statements
num_customers = 500
num_products = 50
num_orders = 2000
num_order_items = 5000

sql_statements = []
sql_statements.append("-- ==============================================================================\n")
sql_statements.append("-- 02_mock_data.sql\n")
sql_statements.append("-- Description: DML script to seed the database with mock data.\n")
sql_statements.append("-- ==============================================================================\n\n")

# Generate Customers
sql_statements.append("-- Inserting Customers\n")
sql_statements.append("INSERT INTO customers (customer_id, first_name, last_name, email, country, registration_date) VALUES\n")
customer_values = []
for i in range(1, num_customers + 1):
    fname = fake.first_name().replace("'", "")
    lname = fake.last_name().replace("'", "")
    email = fake.email()
    country = fake.country().replace("'", "")
    # Registration date between 2 years ago and 1 month ago
    reg_date = fake.date_between(start_date='-2y', end_date='-1m')
    customer_values.append(f"({i}, '{fname}', '{lname}', '{email}', '{country}', '{reg_date}')")

sql_statements.append(",\n".join(customer_values) + ";\n\n")

# Generate Products
sql_statements.append("-- Inserting Products\n")
sql_statements.append("INSERT INTO products (product_id, product_name, category, cost_price, retail_price) VALUES\n")
categories = ['Electronics', 'Clothing', 'Home & Kitchen', 'Sports', 'Books']
product_values = []
for i in range(1, num_products + 1):
    name = fake.word().capitalize() + " " + fake.word().capitalize()
    cat = random.choice(categories)
    cost = round(random.uniform(10.0, 500.0), 2)
    retail = round(cost * random.uniform(1.2, 2.5), 2) # Profit margin between 20% and 150%
    product_values.append(f"({i}, '{name}', '{cat}', {cost}, {retail})")

sql_statements.append(",\n".join(product_values) + ";\n\n")

# Generate Orders
sql_statements.append("-- Inserting Orders\n")
sql_statements.append("INSERT INTO orders (order_id, customer_id, order_date, status) VALUES\n")
order_values = []
statuses = ['Completed', 'Completed', 'Completed', 'Completed', 'Pending', 'Cancelled']
for i in range(1, num_orders + 1):
    cust_id = random.randint(1, num_customers)
    # Order date must be after registration date, but for simplicity, just last 2 years
    order_date = fake.date_time_between(start_date='-2y', end_date='now')
    status = random.choice(statuses)
    order_values.append(f"({i}, {cust_id}, '{order_date}', '{status}')")

sql_statements.append(",\n".join(order_values) + ";\n\n")

# Generate Order Items
sql_statements.append("-- Inserting Order Items\n")
sql_statements.append("INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price) VALUES\n")
item_values = []
for i in range(1, num_order_items + 1):
    order_id = random.randint(1, num_orders)
    prod_id = random.randint(1, num_products)
    qty = random.randint(1, 5)
    # Need to fetch retail price, but for mock script we'll just fake it, 
    # though in reality it should match the product table. We will just use a random price.
    price = round(random.uniform(15.0, 800.0), 2)
    item_values.append(f"({i}, {order_id}, {prod_id}, {qty}, {price})")

sql_statements.append(",\n".join(item_values) + ";\n")

# 3. Save the SQL file
with open(sql_mock_file, 'w', encoding='utf-8') as f:
    f.writelines(sql_statements)
    
print(f"Mock data SQL saved to {sql_mock_file}.")

# 4. Execute the mock data script in DuckDB
with open(sql_mock_file, 'r', encoding='utf-8') as f:
    mock_sql = f.read()
    con.execute(mock_sql)

print("Mock data successfully inserted into DuckDB!")
con.close()
print("Setup complete. You can now run the Streamlit dashboard.")
