#!/usr/bin/env python3
"""
Script para inspecionar a assinatura correta das integrations
"""

import sys
import os
import inspect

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

print("=== INSPECTING INTEGRATION SIGNATURES ===")

try:
    from universal_mcp.integrations import ApiKeyIntegration, OAuthIntegration
    
    print("✅ ApiKeyIntegration imported successfully")
    print("✅ OAuthIntegration imported successfully")
    
    # Inspeciona assinaturas
    print("\n--- ApiKeyIntegration.__init__ signature ---")
    sig = inspect.signature(ApiKeyIntegration.__init__)
    print(f"Parameters: {list(sig.parameters.keys())}")
    
    print("\n--- OAuthIntegration.__init__ signature ---")
    sig = inspect.signature(OAuthIntegration.__init__)
    print(f"Parameters: {list(sig.parameters.keys())}")
    
    # Testa instanciação simples
    print("\n--- Testing simple instantiation ---")
    
    # ApiKeyIntegration
    try:
        integration = ApiKeyIntegration(name="test", store=None)
        print("✅ ApiKeyIntegration instantiated successfully")
        print(f"  Type: {type(integration)}")
    except Exception as e:
        print(f"❌ ApiKeyIntegration instantiation failed: {e}")
    
    # OAuthIntegration  
    try:
        integration = OAuthIntegration(name="test", store=None)
        print("✅ OAuthIntegration instantiated successfully")
        print(f"  Type: {type(integration)}")
    except Exception as e:
        print(f"❌ OAuthIntegration instantiation failed: {e}")
        
except ImportError as e:
    print(f"❌ Import failed: {e}")