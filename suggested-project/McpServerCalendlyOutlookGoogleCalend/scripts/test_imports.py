import sys
import os

# Add provider source directories to Python path
sys.path.insert(0, os.path.join(os.getcwd(), 'providers', 'calendly', 'src'))
sys.path.insert(0, os.path.join(os.getcwd(), 'providers', 'google_calendar', 'src'))
sys.path.insert(0, os.path.join(os.getcwd(), 'providers', 'outlook', 'src'))

print("Testing imports with manual path setup...")
print(f"Current working directory: {os.getcwd()}")
print(f"Python path: {sys.path}")

# Test imports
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
    print(f"❌ Universal MCP import failed: {e}")