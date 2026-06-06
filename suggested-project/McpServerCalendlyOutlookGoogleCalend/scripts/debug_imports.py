#!/usr/bin/env python3
"""
Debug script to check Python path and test imports
"""

import sys
import os

print("=== DEBUG: Python Import Diagnostics ===")
print(f"Python executable: {sys.executable}")
print(f"Current working directory: {os.getcwd()}")
print("\nPython path:")
for i, path in enumerate(sys.path):
    print(f"  {i}: {path}")

print("\n=== Testing package availability ===")

# Test if we can import site packages
packages_to_test = [
    'universal_mcp',
    'universal_mcp_calendly', 
    'universal_mcp_google_calendar',
    'universal_mcp_outlook'
]

for package in packages_to_test:
    try:
        __import__(package)
        print(f"✅ {package} is available")
    except ImportError as e:
        print(f"❌ {package} NOT available: {e}")

print("\n=== Testing specific imports ===")

# Test specific imports
try:
    from universal_mcp_calendly.app import CalendlyApp
    print("✅ CalendlyApp imported successfully")
except ImportError as e:
    print(f"❌ CalendlyApp import failed: {e}")

try:
    from universal_mcp_google_calendar.app import GoogleCalendarApp
    print("✅ GoogleCalendarApp imported successfully")
except ImportError as e:
    print(f"❌ GoogleCalendarApp import failed: {e}")

try:
    from universal_mcp_outlook.app import OutlookApp
    print("✅ OutlookApp imported successfully")
except ImportError as e:
    print(f"❌ OutlookApp import failed: {e}")

try:
    from universal_mcp.integrations import ApiKeyIntegration, OAuthIntegration
    print("✅ Universal MCP integrations imported successfully")
except ImportError as e:
    print(f"❌ Universal MCP integrations import failed: {e}")