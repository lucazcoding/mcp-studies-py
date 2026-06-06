#!/usr/bin/env python3
"""
Test script to verify database connection
"""
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from infra.database.init_db import test_connection

def main():
    print("Testing database connection...")
    
    if test_connection():
        print("✅ Database connection successful!")
        return 0
    else:
        print("❌ Database connection failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())