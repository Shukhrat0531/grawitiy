"""
Migration script to add remaining_kg column to batches table
"""
from sqlalchemy import create_engine, text
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import engine

def migrate():
    """Add remaining_kg column to batches table"""
    with engine.begin() as conn:
        try:
            # Check if column already exists
            result = conn.execute(text("PRAGMA table_info(batches)"))
            columns = [row[1] for row in result]
            
            if 'remaining_kg' not in columns:
                print("Adding remaining_kg column to batches table...")
                
                # Add column
                conn.execute(text("ALTER TABLE batches ADD COLUMN remaining_kg FLOAT"))
                
                # Set remaining_kg = quantity_kg for existing batches
                conn.execute(text("UPDATE batches SET remaining_kg = quantity_kg WHERE remaining_kg IS NULL"))
                
                print("✅ Migration completed successfully!")
            else:
                print("ℹ️  Column remaining_kg already exists, skipping migration.")
                
        except Exception as e:
            print(f"❌ Migration failed: {e}")
            raise

if __name__ == "__main__":
    migrate()
