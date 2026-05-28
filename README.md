# 📊 E-Commerce Data Warehouse Analytics

![SQL](https://img.shields.io/badge/SQL-PostgreSQL%20Syntax-blue?style=for-the-badge&logo=postgresql)
![Python](https://img.shields.io/badge/Python-3.9+-yellow?style=for-the-badge&logo=python)
![DuckDB](https://img.shields.io/badge/DuckDB-OLAP-orange?style=for-the-badge)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit)

An advanced **SQL Data Analytics Portfolio Project** designed to demonstrate complex data extraction, transformation, and business intelligence (BI) visualization. 

This project simulates a fully functioning E-Commerce Data Warehouse. It generates thousands of realistic, interrelated transactions using Python, stores them in a local **DuckDB** analytical database, and uses advanced SQL to power a real-time, interactive **Streamlit Executive Dashboard**.

---

## 🎯 Project Objective

The goal of this project is to showcase proficiency in **Advanced SQL** by answering complex, real-world business questions. Rather than simply writing static queries, this repository implements an end-to-end ELT (Extract, Load, Transform) pipeline leading directly into a BI frontend.

### 💡 Advanced SQL Techniques Demonstrated:
- **Window Functions** (`LAG()`, `RANK()`, `PERCENT_RANK()`)
- **Common Table Expressions (CTEs)** for modular data transformation.
- **Date-Math & Time-Series Aggregation** (`DATE_TRUNC`, `EXTRACT`, `AGE`)
- **Complex JOINs** across heavily normalized schemas (Customers, Orders, Products, Items).
- **OLAP Processing** optimized through DuckDB's columnar storage.

---

## 🧠 Business Questions Answered

The dashboard dynamically executes the following SQL scripts to extract actionable insights:

1. **Financial Velocity (Month-over-Month Growth):** 
   - *Query:* Uses `LAG() OVER(...)` to compare revenue against the preceding month.
   - *Insight:* Highlights seasonal peaks and warns of revenue deceleration.
2. **Customer Loyalty (Cohort Retention Heatmap):**
   - *Query:* Uses CTEs to group users by acquisition month and tracks their activity offset in subsequent months.
   - *Insight:* Identifies exact churn drop-off periods to trigger automated marketing re-engagement.
3. **Inventory Strategy (True Profitability Ranking):**
   - *Query:* Uses `RANK() OVER(PARTITION BY...)` to rank products based strictly on net profit margin (Revenue minus Cost), filtering out high-volume/low-margin vanity metrics.
   - *Insight:* Isolates the "Cash Cows" of each product category to optimize supply chain priority.
4. **Target Marketing (Identifying LTV "Whales"):**
   - *Query:* Uses `PERCENT_RANK()` to assign lifetime value (LTV) percentiles to the entire customer base, dynamically isolating the top 5% highest spenders.
   - *Insight:* Provides a highly targeted roster for VIP Loyalty Programs.

---

## 🏗️ Architecture & Stack

1. **Data Generation (`setup_db.py`):** Uses the `Faker` library to generate highly realistic, weighted e-commerce data.
2. **Storage (`ecommerce.duckdb`):** An embedded columnar OLAP database that processes PostgreSQL-flavored syntax at lightning speed.
3. **Frontend (`dashboard.py`):** A Streamlit application using `plotly.express` to translate SQL outputs into interactive, executive-ready charts.

---

## 🚀 How to Run Locally

You can run this entire data pipeline and dashboard on your local machine in minutes.

### 1. Clone the repository
```bash
git clone https://github.com/Emmarhv/sql-ecommerce-analytics.git
cd sql-ecommerce-analytics
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate the Database
Run the setup script. This will dynamically generate thousands of customers, products, and orders, and inject them into `ecommerce.duckdb`.
```bash
python setup_db.py
```

### 4. Launch the Executive Dashboard
Start the interactive BI application.
```bash
streamlit run dashboard.py
```
The dashboard will open automatically in your browser at `http://localhost:8501`.

---

## 📂 Repository Structure

```text
sql-ecommerce-analytics/
│
├── sql/
│   ├── 01_schema.sql             # DDL: Table creation scripts
│   └── 03_advanced_queries.sql   # DML: The core analytical SQL queries
│
├── setup_db.py                   # Python script to generate mock data
├── dashboard.py                  # Streamlit BI Frontend
├── requirements.txt              # Project dependencies
├── ecommerce.duckdb              # Generated Local Database (Created after running setup)
└── README.md                     # Project documentation
```

---
*Created as a demonstration of advanced Data Analytics, SQL architecture, and Python BI integration.*
