#!/usr/bin/env python3
"""
Test script to fix import issues by manually adding virtual environment paths
"""

import sys
import os

# Add virtual environment site-packages to Python path manually
venv_path = r"C:\Users\corre\OneDrive\Documents\StudiesWork\suggested-project\McpServerCalendlyOutlookGoogleCalend\venv"
site_packages_path = os.path.join(venv_path, "Lib", "site-packages")

if os.path.exists(site_packages_path):
    if site_packages_path not in sys.path:
        sys.path.insert(0, site_packages_path)
    print(f"✅ Added virtual environment site-packages: {site_packages_path}")
else:
    print(f"❌ Virtual environment site-packages not found: {site_packages_path}")
    print("Please check if the virtual environment is properly created")
    sys.exit(1)

print("\n=== TESTING IMPORTS WITH FIXED PATHS ===")
print(f"Python executable: {sys.executable}")
print(f"Current working directory: {os.getcwd()}")

# Test imports
try:
    from universal_mcp_calendly.app import CalendlyApp
    print("✅ CalendlyApp imported successfully")
    print(f"  CalendlyApp class: {CalendlyApp}")
except ImportError as e:
    print(f"❌ CalendlyApp import failed: {e}")

try:
    from universal_mcp_google_calendar.app import GoogleCalendarApp
    print("✅ GoogleCalendarApp imported successfully")
    print(f"  GoogleCalendarApp class: {GoogleCalendarApp}")
except ImportError as e:
    print(f"❌ GoogleCalendarApp import failed: {e}")

try:
    from universal_mcp_outlook.app import OutlookApp
    print("✅ OutlookApp imported successfully")
    print(f"  OutlookApp class: {OutlookApp}")
except ImportError as e:
    print(f"❌ OutlookApp import failed: {e}")

try:
    from universal_mcp.integrations import ApiKeyIntegration, OAuthIntegration
    print("✅ Universal MCP integrations imported successfully")
    print(f"  ApiKeyIntegration class: {ApiKeyIntegration}")
    print(f"  OAuthIntegration class: {OAuthIntegration}")
except ImportError as e:
    print(f"❌ Universal MCP integrations import failed: {e}")

print("\n=== IMPORT TEST COMPLETED ===")