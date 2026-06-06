#!/usr/bin/env python3
"""
Simple test script to verify basic database functionality
"""
import sys
import os
from datetime import datetime

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from infra.database.config import engine, SessionLocal
from infra.database.models.calendly_token_model import CalendlyTokenModel

def test_basic_operations():
    """Test basic database operations"""
    print("Testing basic database operations...")
    
    # Create a new session
    session = SessionLocal()
    
    try:
        # Test 1: Create a record
        print("1. Creating a new Calendly token...")
        new_token = CalendlyTokenModel(
            personal_access_token="test_token_123"
        )
        session.add(new_token)
        session.commit()
        print(f"✅ Created token with ID: {new_token.id}")
        
        # Test 2: Read the record
        print("2. Reading the created token...")
        retrieved_token = session.query(CalendlyTokenModel).filter_by(id=new_token.id).first()
        if retrieved_token:
            print(f"✅ Retrieved token: {retrieved_token.personal_access_token}")
        else:
            print("❌ Failed to retrieve token")
            return False
        
        # Test 3: Update the record
        print("3. Updating the token...")
        retrieved_token.personal_access_token = "updated_token_456"
        session.commit()
        print(f"✅ Updated token: {retrieved_token.personal_access_token}")
        
        # Test 4: Delete the record
        print("4. Deleting the token...")
        session.delete(retrieved_token)
        session.commit()
        print("✅ Token deleted successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()

def main():
    print("Starting simple database test...")
    
    if test_basic_operations():
        print("🎉 All basic operations passed successfully!")
        return 0
    else:
        print("❌ Basic operations test failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())