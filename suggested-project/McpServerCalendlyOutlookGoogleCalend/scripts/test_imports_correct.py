#!/usr/bin/env python3
"""
Test script to verify Universal MCP provider imports with correct paths
"""

import sys
import os

print("Testing imports with correct paths...")
print(f"Python executable: {sys.executable}")
print(f"Current working directory: {os.getcwd()}")

# Test imports directly without modifying sys.path
print("\n" + "="*60)
print("TESTING DIRECT IMPORTS")
print("="*60)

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
    print(f"❌ Universal MCP import failed: {e}")

print("\n" + "="*60)
print("TESTING PACKAGE AVAILABILITY")
print("="*60)

# Test if packages are available in site-packages
try:
    import universal_mcp
    print("✅ universal_mcp package available")
    print(f"  Version: {universal_mcp.__version__ if hasattr(universal_mcp, '__version__') else 'Not specified'}")
except ImportError as e:
    print(f"❌ universal_mcp package not available: {e}")

try:
    import universal_mcp_calendly
    print("✅ universal_mcp_calendly package available")
    print(f"  Version: {universal_mcp_calendly.__version__ if hasattr(universal_mcp_calendly, '__version__') else 'Not specified'}")
except ImportError as e:
    print(f"❌ universal_mcp_calendly package not available: {e}")

try:
    import universal_mcp_google_calendar
    print("✅ universal_mcp_google_calendar package available")
    print(f"  Version: {universal_mcp_google_calendar.__version__ if hasattr(universal_mcp_google_calendar, '__version__') else 'Not specified'}")
except ImportError as e:
    print(f"❌ universal_mcp_google_calendar package not available: {e}")

try:
    import universal_mcp_outlook
    print("✅ universal_mcp_outlook package available")
    print(f"  Version: {universal_mcp_outlook.__version__ if hasattr(universal_mcp_outlook, '__version__') else 'Not specified'}")
except ImportError as e:
    print(f"❌ universal_mcp_outlook package not available: {e}")

print("\n" + "="*60)
print("IMPORT TEST COMPLETED")
print("="*60)