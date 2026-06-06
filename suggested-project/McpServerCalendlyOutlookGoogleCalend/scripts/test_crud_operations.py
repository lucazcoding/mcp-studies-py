#!/usr/bin/env python3
"""
Test script to verify CRUD operations for all token models
"""
import sys
import os
from datetime import datetime, timedelta

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from infra.database.config import get_db
from infra.database.repositories.calendly_repository_impl import CalendlyRepositoryImpl
from infra.database.repositories.google_calendar_repository_impl import GoogleCalendarRepositoryImpl
from infra.database.repositories.outlook_repository_impl import OutlookRepositoryImpl
from domain.entities.calendly_token import CalendlyToken
from domain.entities.google_calendar_token import GoogleCalendarToken
from domain.entities.outlook_token import OutlookToken

def test_calendly_crud():
    """Test CRUD operations for Calendly tokens"""
    print("Testing Calendly CRUD operations...")
    
    with next(get_db()) as db:
        repo = CalendlyRepositoryImpl(db)
        
        # Create
        token = CalendlyToken(
            id=0,  # Will be auto-generated
            personal_access_token="test_calendly_token_123",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        saved_token = repo.save(token)
        print(f"✅ Created Calendly token with ID: {saved_token.id}")
        
        # Read
        retrieved_token = repo.find_by_id(saved_token.id)
        assert retrieved_token is not None
        print(f"✅ Read Calendly token: {retrieved_token.personal_access_token}")
        
        # Update
        retrieved_token.update_token("updated_calendly_token_456")
        updated_token = repo.update(retrieved_token)
        print(f"✅ Updated Calendly token: {updated_token.personal_access_token}")
        
        # Delete
        delete_result = repo.delete(updated_token.id)
        assert delete_result
        print("✅ Deleted Calendly token")
        
        print("✅ All Calendly CRUD operations passed!")

def test_google_calendar_crud():
    """Test CRUD operations for Google Calendar tokens"""
    print("Testing Google Calendar CRUD operations...")
    
    with next(get_db()) as db:
        repo = GoogleCalendarRepositoryImpl(db)
        
        # Create
        token = GoogleCalendarToken(
            id=0,
            access_token="google_access_token_123",
            refresh_token="google_refresh_token_123",
            client_id="google_client_id_123",
            client_secret="google_client_secret_123",
            token_expiry=datetime.now() + timedelta(hours=1),
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        saved_token = repo.save(token)
        print(f"✅ Created Google Calendar token with ID: {saved_token.id}")
        
        # Read
        retrieved_token = repo.find_by_id(saved_token.id)
        assert retrieved_token is not None
        print(f"✅ Read Google Calendar token for client: {retrieved_token.client_id}")
        
        # Update
        retrieved_token.update_tokens(
            "updated_google_access_token_456",
            "updated_google_refresh_token_456",
            datetime.now() + timedelta(hours=2)
        )
        updated_token = repo.update(retrieved_token)
        print(f"✅ Updated Google Calendar token: {updated_token.access_token}")
        
        # Delete
        delete_result = repo.delete(updated_token.id)
        assert delete_result
        print("✅ Deleted Google Calendar token")
        
        print("✅ All Google Calendar CRUD operations passed!")

def test_outlook_crud():
    """Test CRUD operations for Outlook tokens"""
    print("Testing Outlook CRUD operations...")
    
    with next(get_db()) as db:
        repo = OutlookRepositoryImpl(db)
        
        # Create
        token = OutlookToken(
            id=0,
            access_token="outlook_access_token_123",
            refresh_token="outlook_refresh_token_123",
            client_id="outlook_client_id_123",
            client_secret="outlook_client_secret_123",
            tenant_id="outlook_tenant_id_123",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        saved_token = repo.save(token)
        print(f"✅ Created Outlook token with ID: {saved_token.id}")
        
        # Read
        retrieved_token = repo.find_by_id(saved_token.id)
        assert retrieved_token is not None
        print(f"✅ Read Outlook token for tenant: {retrieved_token.tenant_id}")
        
        # Update
        retrieved_token.update_tokens(
            "updated_outlook_access_token_456",
            "updated_outlook_refresh_token_456"
        )
        updated_token = repo.update(retrieved_token)
        print(f"✅ Updated Outlook token: {updated_token.access_token}")
        
        # Delete
        delete_result = repo.delete(updated_token.id)
        assert delete_result
        print("✅ Deleted Outlook token")
        
        print("✅ All Outlook CRUD operations passed!")

def main():
    try:
        print("Starting CRUD operations test...")
        
        test_calendly_crud()
        test_google_calendar_crud()
        test_outlook_crud()
        
        print("🎉 All CRUD operations tests passed successfully!")
        return 0
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())