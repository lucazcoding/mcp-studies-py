#!/usr/bin/env python3
"""
Script to initialize the database by creating all tables
"""
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from infra.database.init_db import init_database, test_connection

def main():
    print("Initializing database...")
    
    # First test the connection
    if not test_connection():
        print("❌ Database connection failed! Cannot initialize tables.")
        return 1
    
    # Initialize the database tables
    try:
        init_database()
        print("✅ Database initialized successfully!")
        return 0
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())