"""
E-commerce Data Ingestion Script
Loads CSV files into SQLite database with proper schema and constraints
"""

import sqlite3
import pandas as pd
import os
from pathlib import Path

# Database configuration
DB_NAME = 'ecom.db'
DATA_DIR = Path(__file__).parent.parent / 'data'

def create_database():
    """Create SQLite database and establish connection"""
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        print(f"Removed existing database: {DB_NAME}")
    
    conn = sqlite3.connect(DB_NAME)
    print(f"Created database: {DB_NAME}")
    return conn

def create_tables(conn):
    """Create all tables with schema and foreign key constraints"""
    cursor = conn.cursor()
    
    # Enable foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON")
    
    # Create customers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT,
            created_at TEXT NOT NULL
        )
    """)
    print("✓ Created table: customers")
    
    # Create products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL CHECK(price >= 0)
        )
    """)
    print("✓ Created table: products")
    
    # Create orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('pending', 'processing', 'completed', 'cancelled')),
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)
    print("✓ Created table: orders")
    
    # Create order_items table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            subtotal REAL NOT NULL CHECK(subtotal >= 0),
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)
    print("✓ Created table: order_items")
    
    # Create payments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            amount REAL NOT NULL CHECK(amount >= 0),
            payment_method TEXT NOT NULL CHECK(payment_method IN ('credit_card', 'debit_card', 'paypal', 'cash', 'bank_transfer')),
            payment_date TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    """)
    print("✓ Created table: payments")
    
    conn.commit()
    print("\nAll tables created successfully!")

def create_indexes(conn):
    """Create indexes for better query performance"""
    cursor = conn.cursor()
    
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id)",
        "CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status)",
        "CREATE INDEX IF NOT EXISTS idx_orders_order_date ON orders(order_date)",
        "CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id)",
        "CREATE INDEX IF NOT EXISTS idx_order_items_product_id ON order_items(product_id)",
        "CREATE INDEX IF NOT EXISTS idx_payments_order_id ON payments(order_id)",
        "CREATE INDEX IF NOT EXISTS idx_payments_payment_method ON payments(payment_method)",
        "CREATE INDEX IF NOT EXISTS idx_products_category ON products(category)",
        "CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(email)"
    ]
    
    for index_sql in indexes:
        cursor.execute(index_sql)
    
    conn.commit()
    print("\n✓ All indexes created successfully!")

def load_csv_to_table(conn, csv_file, table_name):
    """Load CSV file into SQLite table"""
    csv_path = DATA_DIR / csv_file
    
    if not csv_path.exists():
        print(f"✗ Error: {csv_path} not found!")
        return 0
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_path)
        print(f"\nLoading {csv_file}...")
        print(f"  Rows in CSV: {len(df)}")
        
        # Insert data into table
        df.to_sql(table_name, conn, if_exists='append', index=False)
        
        # Verify insertion
        cursor = conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"  ✓ Inserted {len(df)} rows into {table_name}")
        print(f"  Total rows in {table_name}: {count}")
        
        return len(df)
    except Exception as e:
        print(f"✗ Error loading {csv_file}: {str(e)}")
        return 0

def verify_data_integrity(conn):
    """Verify data integrity and foreign key constraints"""
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("DATA INTEGRITY VERIFICATION")
    print("="*60)
    
    # Count records in each table
    tables = ['customers', 'products', 'orders', 'order_items', 'payments']
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {table:20s}: {count:6d} records")
    
    # Verify foreign key constraints
    print("\nForeign Key Verification:")
    
    # Check for orphaned orders (customer_id doesn't exist)
    cursor.execute("""
        SELECT COUNT(*) FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """)
    orphaned_orders = cursor.fetchone()[0]
    print(f"  Orphaned orders: {orphaned_orders}")
    
    # Check for orphaned order_items (order_id doesn't exist)
    cursor.execute("""
        SELECT COUNT(*) FROM order_items oi
        LEFT JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_id IS NULL
    """)
    orphaned_items = cursor.fetchone()[0]
    print(f"  Orphaned order_items: {orphaned_items}")
    
    # Check for orphaned order_items (product_id doesn't exist)
    cursor.execute("""
        SELECT COUNT(*) FROM order_items oi
        LEFT JOIN products p ON oi.product_id = p.product_id
        WHERE p.product_id IS NULL
    """)
    orphaned_products = cursor.fetchone()[0]
    print(f"  Order items with invalid products: {orphaned_products}")
    
    # Check for orphaned payments (order_id doesn't exist)
    cursor.execute("""
        SELECT COUNT(*) FROM payments p
        LEFT JOIN orders o ON p.order_id = o.order_id
        WHERE o.order_id IS NULL
    """)
    orphaned_payments = cursor.fetchone()[0]
    print(f"  Orphaned payments: {orphaned_payments}")
    
    if orphaned_orders == 0 and orphaned_items == 0 and orphaned_products == 0 and orphaned_payments == 0:
        print("\n✓ All foreign key constraints are valid!")
    else:
        print("\n✗ Warning: Some foreign key constraints are violated!")

def main():
    """Main execution function"""
    print("="*60)
    print("E-COMMERCE DATA INGESTION TO SQLITE")
    print("="*60)
    print()
    
    # Create database
    conn = create_database()
    
    try:
        # Create tables
        print("\nCreating database schema...")
        create_tables(conn)
        
        # Load CSV files in order (respecting foreign key dependencies)
        print("\n" + "="*60)
        print("LOADING CSV FILES")
        print("="*60)
        
        csv_files = [
            ('customers.csv', 'customers'),
            ('products.csv', 'products'),
            ('orders.csv', 'orders'),
            ('order_items.csv', 'order_items'),
            ('payments.csv', 'payments')
        ]
        
        total_rows = 0
        for csv_file, table_name in csv_files:
            rows = load_csv_to_table(conn, csv_file, table_name)
            total_rows += rows
        
        # Create indexes
        print("\n" + "="*60)
        print("CREATING INDEXES")
        print("="*60)
        create_indexes(conn)
        
        # Verify data integrity
        verify_data_integrity(conn)
        
        # Final summary
        print("\n" + "="*60)
        print("INGESTION COMPLETE")
        print("="*60)
        print(f"Database: {DB_NAME}")
        print(f"Total rows loaded: {total_rows}")
        print(f"Database file size: {os.path.getsize(DB_NAME) / 1024:.2f} KB")
        print("\n✓ All data has been successfully loaded into SQLite!")
        
    except Exception as e:
        print(f"\n✗ Error during ingestion: {str(e)}")
        raise
    finally:
        conn.close()
        print(f"\nDatabase connection closed.")

if __name__ == "__main__":
    main()

