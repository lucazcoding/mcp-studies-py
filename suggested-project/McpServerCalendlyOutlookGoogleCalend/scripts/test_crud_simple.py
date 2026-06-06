#!/usr/bin/env python3
"""
Teste CRUD simples e eficaz para todos os modelos de tokens
"""
import sys
import os
from datetime import datetime, timedelta

# Adicionar o diretório src ao path do Python
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from infra.database.config import SessionLocal
from infra.database.models.calendly_token_model import CalendlyTokenModel
from infra.database.models.google_calendar_token_model import GoogleCalendarTokenModel
from infra.database.models.outlook_token_model import OutlookTokenModel

def test_calendly_crud():
    """Teste CRUD para Calendly tokens"""
    print("\n=== Testando CRUD do Calendly ===")
    
    session = SessionLocal()
    
    try:
        # Create
        print("1. Criando token Calendly...")
        new_token = CalendlyTokenModel(
            personal_access_token="calendly_test_token_123"
        )
        session.add(new_token)
        session.commit()
        print(f"✅ Token criado com ID: {new_token.id}")
        
        # Read
        print("2. Lendo token criado...")
        retrieved_token = session.query(CalendlyTokenModel).filter_by(id=new_token.id).first()
        if retrieved_token:
            print(f"✅ Token lido: {retrieved_token.personal_access_token}")
        else:
            print("❌ Falha ao ler token")
            return False
        
        # Update
        print("3. Atualizando token...")
        retrieved_token.personal_access_token = "calendly_updated_token_456"
        session.commit()
        print(f"✅ Token atualizado: {retrieved_token.personal_access_token}")
        
        # Delete
        print("4. Deletando token...")
        session.delete(retrieved_token)
        session.commit()
        print("✅ Token deletado com sucesso")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste Calendly: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()

def test_google_calendar_crud():
    """Teste CRUD para Google Calendar tokens"""
    print("\n=== Testando CRUD do Google Calendar ===")
    
    session = SessionLocal()
    
    try:
        # Create
        print("1. Criando token Google Calendar...")
        new_token = GoogleCalendarTokenModel(
            access_token="google_access_123",
            refresh_token="google_refresh_123",
            client_id="google_client_123",
            client_secret="google_secret_123",
            token_expiry=datetime.now() + timedelta(hours=1)
        )
        session.add(new_token)
        session.commit()
        print(f"✅ Token criado com ID: {new_token.id}")
        
        # Read
        print("2. Lendo token criado...")
        retrieved_token = session.query(GoogleCalendarTokenModel).filter_by(id=new_token.id).first()
        if retrieved_token:
            print(f"✅ Token lido - Client ID: {retrieved_token.client_id}")
        else:
            print("❌ Falha ao ler token")
            return False
        
        # Update
        print("3. Atualizando token...")
        retrieved_token.access_token = "google_updated_access_456"
        session.commit()
        print(f"✅ Token atualizado: {retrieved_token.access_token}")
        
        # Delete
        print("4. Deletando token...")
        session.delete(retrieved_token)
        session.commit()
        print("✅ Token deletado com sucesso")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste Google Calendar: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()

def test_outlook_crud():
    """Teste CRUD para Outlook tokens"""
    print("\n=== Testando CRUD do Outlook ===")
    
    session = SessionLocal()
    
    try:
        # Create
        print("1. Criando token Outlook...")
        new_token = OutlookTokenModel(
            access_token="outlook_access_123",
            refresh_token="outlook_refresh_123",
            client_id="outlook_client_123",
            client_secret="outlook_secret_123",
            tenant_id="outlook_tenant_123"
        )
        session.add(new_token)
        session.commit()
        print(f"✅ Token criado com ID: {new_token.id}")
        
        # Read
        print("2. Lendo token criado...")
        retrieved_token = session.query(OutlookTokenModel).filter_by(id=new_token.id).first()
        if retrieved_token:
            print(f"✅ Token lido - Tenant ID: {retrieved_token.tenant_id}")
        else:
            print("❌ Falha ao ler token")
            return False
        
        # Update
        print("3. Atualizando token...")
        retrieved_token.access_token = "outlook_updated_access_456"
        session.commit()
        print(f"✅ Token atualizado: {retrieved_token.access_token}")
        
        # Delete
        print("4. Deletando token...")
        session.delete(retrieved_token)
        session.commit()
        print("✅ Token deletado com sucesso")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste Outlook: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        session.close()

def main():
    print("Iniciando testes CRUD completos...")
    
    success_count = 0
    total_tests = 3
    
    # Testar Calendly
    if test_calendly_crud():
        success_count += 1
    
    # Testar Google Calendar
    if test_google_calendar_crud():
        success_count += 1
    
    # Testar Outlook
    if test_outlook_crud():
        success_count += 1
    
    print(f"\n📊 Resultado: {success_count}/{total_tests} testes passaram")
    
    if success_count == total_tests:
        print("🎉 Todos os testes CRUD passaram com sucesso!")
        return 0
    else:
        print("❌ Alguns testes falharam!")
        return 1

if __name__ == "__main__":
    sys.exit(main())