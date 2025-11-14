# E-Commerce Data Project

A complete e-commerce data pipeline project that demonstrates data ingestion, storage, and analysis using CSV files, SQLite database, and SQL queries.

## Project Purpose

This project provides an end-to-end solution for:
- Storing e-commerce transaction data in structured CSV format
- Ingesting CSV data into a SQLite database with proper schema and constraints
- Performing analytical queries on the e-commerce data
- Demonstrating best practices for data engineering workflows

## Project Structure

```
ecom-project/
├── data/                    # CSV data files
│   ├── customers.csv
│   ├── products.csv
│   ├── orders.csv
│   ├── order_items.csv
│   └── payments.csv
├── ingestion/               # Data ingestion scripts
│   └── load_to_sqlite.py
├── sql/                     # SQL analysis queries
│   └── analysis_queries.sql
├── .gitignore
└── README.md
```

## CSV File Format and Schema

### customers.csv
Contains customer information:
- `customer_id` (INTEGER, PRIMARY KEY): Unique customer identifier
- `name` (TEXT): Customer full name
- `email` (TEXT, UNIQUE): Customer email address
- `phone` (TEXT): Customer phone number
- `created_at` (TEXT): Account creation timestamp

**Sample Data:** 150 customers

### products.csv
Contains product catalog:
- `product_id` (INTEGER, PRIMARY KEY): Unique product identifier
- `product_name` (TEXT): Product name
- `category` (TEXT): Product category (e.g., Electronics, Clothing, Home & Kitchen)
- `price` (REAL): Product price in USD

**Sample Data:** 200 products

### orders.csv
Contains order information:
- `order_id` (INTEGER, PRIMARY KEY): Unique order identifier
- `customer_id` (INTEGER, FOREIGN KEY): References customers.customer_id
- `order_date` (TEXT): Order placement timestamp
- `status` (TEXT): Order status (pending, processing, completed, cancelled)

**Sample Data:** 195 orders

### order_items.csv
Contains individual items within orders:
- `order_item_id` (INTEGER, PRIMARY KEY): Unique order item identifier
- `order_id` (INTEGER, FOREIGN KEY): References orders.order_id
- `product_id` (INTEGER, FOREIGN KEY): References products.product_id
- `quantity` (INTEGER): Quantity of product ordered
- `subtotal` (REAL): Line item total (quantity × unit price)

**Sample Data:** 391 order items

### payments.csv
Contains payment transaction information:
- `payment_id` (INTEGER, PRIMARY KEY): Unique payment identifier
- `order_id` (INTEGER, FOREIGN KEY): References orders.order_id
- `amount` (REAL): Payment amount in USD
- `payment_method` (TEXT): Payment method (credit_card, debit_card, paypal, cash, bank_transfer)
- `payment_date` (TEXT): Payment transaction timestamp

**Sample Data:** 195 payment records

## Prerequisites

- Python 3.7 or higher
- pandas library (`pip install pandas`)
- SQLite3 (usually included with Python)

## How to Run the Ingestion Script

1. **Navigate to the project directory:**
   ```bash
   cd ecom-project
   ```

2. **Install required Python packages:**
   ```bash
   pip install pandas
   ```

3. **Run the ingestion script:**
   ```bash
   python ingestion/load_to_sqlite.py
   ```

   The script will:
   - Create a new SQLite database named `ecom.db`
   - Create all tables with proper schema and foreign key constraints
   - Load data from all CSV files in the correct order
   - Create indexes for better query performance
   - Verify data integrity and print verification logs

4. **Expected Output:**
   ```
   ============================================================
   E-COMMERCE DATA INGESTION TO SQLITE
   ============================================================
   
   Created database: ecom.db
   
   Creating database schema...
   ✓ Created table: customers
   ✓ Created table: products
   ✓ Created table: orders
   ✓ Created table: order_items
   ✓ Created table: payments
   
   All tables created successfully!
   
   [Loading progress for each CSV file...]
   
   ✓ All data has been successfully loaded into SQLite!
   ```

## How to Run the SQL Analysis Queries

### Option 1: Using SQLite Command Line

1. **Run all queries at once:**
   ```bash
   sqlite3 ecom.db < sql/analysis_queries.sql
   ```

2. **Run queries interactively:**
   ```bash
   sqlite3 ecom.db
   ```
   Then copy and paste individual queries from `sql/analysis_queries.sql`

### Option 2: Using Python

```python
import sqlite3

conn = sqlite3.connect('ecom.db')
cursor = conn.cursor()

# Read and execute queries
with open('sql/analysis_queries.sql', 'r') as f:
    queries = f.read()
    cursor.executescript(queries)

# Or execute individual queries
cursor.execute("SELECT * FROM customers LIMIT 5")
results = cursor.fetchall()
print(results)

conn.close()
```

### Option 3: Using a Database GUI Tool

Open `ecom.db` using tools like:
- DB Browser for SQLite
- DBeaver
- SQLiteStudio
- VS Code SQLite extension

Then run queries from `sql/analysis_queries.sql`

## Available Analysis Queries

The `analysis_queries.sql` file contains 8 analytical queries:

1. **Total Revenue by Customer** - Shows total spending per customer
2. **Complete Order Details** - Comprehensive order view with all related data
3. **Top 10 Products by Quantity Sold** - Best-selling products analysis
4. **Revenue Grouped by Payment Method** - Payment method distribution
5. **Customer-wise Order Count and Total Order Value** - Customer statistics
6. **Monthly Revenue Trend** - Revenue trends over time
7. **Product Category Performance** - Category-wise sales analysis
8. **Customer Lifetime Value Analysis** - Customer segmentation by value

## Database Schema

```
customers (customer_id PK, name, email, phone, created_at)
    ↓
orders (order_id PK, customer_id FK, order_date, status)
    ↓                    ↓
payments            order_items
(payment_id PK,     (order_item_id PK,
 order_id FK,        order_id FK,
 amount,             product_id FK,
 payment_method,     quantity,
 payment_date)       subtotal)
                        ↓
                    products
                    (product_id PK,
                     product_name,
                     category,
                     price)
```

## How to Push the Project to GitHub Using Cursor

### Step 1: Initialize Git Repository

1. Open the terminal in Cursor (View → Terminal or `` Ctrl+` ``)
2. Navigate to the project directory:
   ```bash
   cd ecom-project
   ```

3. Initialize Git repository:
   ```bash
   git init
   ```

### Step 2: Stage All Files

```bash
git add .
```

### Step 3: Create Initial Commit

```bash
git commit -m "Initial commit: E-commerce data project with CSV files, ingestion script, and SQL queries"
```

### Step 4: Connect to GitHub Repository

1. **Create a new repository on GitHub:**
   - Go to https://github.com/new
   - Create a new repository (do NOT initialize with README, .gitignore, or license)
   - Copy the repository URL (e.g., `https://github.com/yourusername/your-repo-name.git`)

2. **Add remote origin:**
   ```bash
   git remote add origin https://github.com/yourusername/your-repo-name.git
   ```

   Replace `yourusername` and `your-repo-name` with your actual GitHub username and repository name.

### Step 5: Push to GitHub

```bash
git branch -M main
git push -u origin main
```

### Alternative: Using Cursor's Git UI

1. **Open Source Control panel:**
   - Click the Source Control icon in the left sidebar (or press `Ctrl+Shift+G`)

2. **Stage changes:**
   - Click the "+" icon next to "Changes" to stage all files
   - Or click the "+" next to individual files

3. **Commit:**
   - Enter commit message: "Initial commit: E-commerce data project"
   - Click the checkmark icon or press `Ctrl+Enter`

4. **Push to GitHub:**
   - Click the "..." menu in Source Control panel
   - Select "Push" or "Push to..."
   - If prompted, enter your GitHub credentials or use GitHub authentication

5. **If repository doesn't exist:**
   - Click "Publish Branch" button
   - Select "GitHub" as the remote
   - Choose to create a private or public repository
   - Cursor will create the repository and push your code

## Troubleshooting

### Issue: ModuleNotFoundError: No module named 'pandas'
**Solution:** Install pandas using `pip install pandas`

### Issue: Foreign key constraint violation
**Solution:** Ensure CSV files are loaded in the correct order (customers → products → orders → order_items → payments)

### Issue: Database file not found
**Solution:** Run the ingestion script first to create `ecom.db`

### Issue: Git push authentication error
**Solution:** 
- Use GitHub Personal Access Token instead of password
- Or configure SSH keys for GitHub
- Or use GitHub Desktop for easier authentication

## License

This project is provided as-is for educational and demonstration purposes.

## Author

Created as part of an end-to-end data engineering workflow demonstration.

