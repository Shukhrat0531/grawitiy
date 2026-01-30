"""
Database migration script to add financial metrics columns to batches table.
Run this if you have an existing database and want to add the new financial tracking features.
"""

import sqlite3
import os

# Path to the database
DB_PATH = os.path.join(os.path.dirname(__file__), 'millerp.db')

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("Adding financial metrics columns to batches table...")
    
    # Add new columns if they don't exist
    try:
        cursor.execute("ALTER TABLE batches ADD COLUMN total_revenue REAL")
        print("✓ Added total_revenue column")
    except sqlite3.OperationalError:
        print("- total_revenue column already exists")
    
    try:
        cursor.execute("ALTER TABLE batches ADD COLUMN total_cost REAL")
        print("✓ Added total_cost column")
    except sqlite3.OperationalError:
        print("- total_cost column already exists")
    
    try:
        cursor.execute("ALTER TABLE batches ADD COLUMN profit REAL")
        print("✓ Added profit column")
    except sqlite3.OperationalError:
        print("- profit column already exists")
    
    try:
        cursor.execute("ALTER TABLE batches ADD COLUMN profitability_percent REAL")
        print("✓ Added profitability_percent column")
    except sqlite3.OperationalError:
        print("- profitability_percent column already exists")
    
    conn.commit()
    conn.close()
    print("\n✅ Migration complete!")

if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}")
        print("No migration needed - database will be created with new schema on first run.")
    else:
        migrate()
