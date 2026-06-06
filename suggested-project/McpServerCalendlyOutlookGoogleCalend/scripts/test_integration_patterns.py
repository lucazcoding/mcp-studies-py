#!/usr/bin/env python3
"""
Script para testar diferentes padrões de instanciação das integrations
"""

import sys
import os

# Adiciona caminhos necessários ao Python path
venv_path = r"C:\Users\corre\OneDrive\Documents\StudiesWork\suggested-project\McpServerCalendlyOutlookGoogleCalend\venv"
site_packages_path = os.path.join(venv_path, "Lib", "site-packages")

if os.path.exists(site_packages_path):
    if site_packages_path not in sys.path:
        sys.path.insert(0, site_packages_path)

provider_paths = [
    os.path.join(os.getcwd(), "..", "providers", "calendly", "src"),
    os.path.join(os.getcwd(), "..", "providers", "google_calendar", "src"),
    os.path.join(os.getcwd(), "..", "providers", "outlook", "src")
]

for path in provider_paths:
    abs_path = os.path.abspath(path)
    if os.path.exists(abs_path):
        if abs_path not in sys.path:
            sys.path.insert(0, abs_path)

print("=== TESTING INTEGRATION PATTERNS ===")

try:
    from universal_mcp.integrations import ApiKeyIntegration, OAuthIntegration
    from universal_mcp_calendly.app import CalendlyApp
    
    print("✅ Imports successful")
    
    # Teste 1: ApiKeyIntegration básica
    print("\n--- Test 1: Basic ApiKeyIntegration ---")
    try:
        integration = ApiKeyIntegration(name="test", store=None)
        print("✅ ApiKeyIntegration básica criada")
        print(f"   Type: {type(integration)}")
        print(f"   Attributes: {[attr for attr in dir(integration) if not attr.startswith('_')]}")
    except Exception as e:
        print(f"❌ Falha na ApiKeyIntegration básica: {e}")
    
    # Teste 2: ApiKeyIntegration com kwargs
    print("\n--- Test 2: ApiKeyIntegration com kwargs ---")
    try:
        integration = ApiKeyIntegration(name="test", store=None, api_key="test_token")
        print("✅ ApiKeyIntegration com api_key no kwargs")
    except Exception as e:
        print(f"❌ Falha na ApiKeyIntegration com api_key: {e}")
    
    # Teste 3: ApiKeyIntegration com credentials dict
    print("\n--- Test 3: ApiKeyIntegration com credentials dict ---")
    try:
        integration = ApiKeyIntegration(name="test", store=None, credentials={"api_key": "test_token"})
        print("✅ ApiKeyIntegration com credentials dict")
    except Exception as e:
        print(f"❌ Falha na ApiKeyIntegration com credentials: {e}")
    
    # Teste 4: Instanciação do CalendlyApp
    print("\n--- Test 4: CalendlyApp instantiation ---")
    try:
        integration = ApiKeyIntegration(name="calendly_test", store=None)
        app = CalendlyApp(integration=integration)
        print("✅ CalendlyApp instanciada com sucesso")
        print(f"   App type: {type(app)}")
        
        # Verifica métodos disponíveis
        methods = [m for m in dir(app) if not m.startswith('_') and callable(getattr(app, m))]
        print(f"   Methods available: {methods[:10]}")  # Mostra os primeiros 10 métodos
        
    except Exception as e:
        print(f"❌ Falha na instanciação do CalendlyApp: {e}")
        import traceback
        traceback.print_exc()
    
    # Teste 5: OAuthIntegration básica
    print("\n--- Test 5: Basic OAuthIntegration ---")
    try:
        integration = OAuthIntegration(name="oauth_test", store=None)
        print("✅ OAuthIntegration básica criada")
        print(f"   Type: {type(integration)}")
    except Exception as e:
        print(f"❌ Falha na OAuthIntegration básica: {e}")
        
    # Teste 6: OAuthIntegration com credenciais
    print("\n--- Test 6: OAuthIntegration com credenciais ---")
    try:
        integration = OAuthIntegration(
            name="oauth_test", 
            store=None,
            client_id="test_client",
            client_secret="test_secret",
            access_token="test_token"
        )
        print("✅ OAuthIntegration com credenciais criada")
    except Exception as e:
        print(f"❌ Falha na OAuthIntegration com credenciais: {e}")
        
    # Teste 7: OAuthIntegration com credentials dict
    print("\n--- Test 7: OAuthIntegration com credentials dict ---")
    try:
        integration = OAuthIntegration(
            name="oauth_test", 
            store=None,
            credentials={
                "client_id": "test_client",
                "client_secret": "test_secret", 
                "access_token": "test_token"
            }
        )
        print("✅ OAuthIntegration com credentials dict")
    except Exception as e:
        print(f"❌ Falha na OAuthIntegration com credentials dict: {e}")

    print("\n=== TEST COMPLETED ===")
    
except ImportError as e:
    print(f"❌ Import failed: {e}")
    import traceback
    traceback.print_exc()