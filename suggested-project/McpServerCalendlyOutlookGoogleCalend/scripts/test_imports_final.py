#!/usr/bin/env python3
"""
Final test script to fix import issues by manually adding all required paths
"""

import sys
import os

print("=== FINAL IMPORT FIX ===")
print(f"Python executable: {sys.executable}")
print(f"Current working directory: {os.getcwd()}")

# Add virtual environment site-packages to Python path
venv_path = r"C:\Users\corre\OneDrive\Documents\StudiesWork\suggested-project\McpServerCalendlyOutlookGoogleCalend\venv"
site_packages_path = os.path.join(venv_path, "Lib", "site-packages")

if os.path.exists(site_packages_path):
    if site_packages_path not in sys.path:
        sys.path.insert(0, site_packages_path)
    print(f"✅ Added virtual environment site-packages: {site_packages_path}")
else:
    print(f"❌ Virtual environment site-packages not found: {site_packages_path}")
    sys.exit(1)

# Manually add the provider source directories (what the .pth files should do)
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
        print(f"✅ Added provider source path: {abs_path}")
    else:
        print(f"❌ Provider source path not found: {abs_path}")

print("\n=== TESTING IMPORTS WITH ALL PATHS ===")

# Test if packages are available
packages = [
    'universal_mcp',
    'universal_mcp_calendly',
    'universal_mcp_google_calendar', 
    'universal_mcp_outlook'
]

print("\nPackage availability:")
for package in packages:
    try:
        __import__(package)
        print(f"✅ {package} is available")
    except ImportError as e:
        print(f"❌ {package} NOT available: {e}")

# Test specific imports
print("\nSpecific imports:")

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

print("\n=== FINAL IMPORT TEST COMPLETED ===")