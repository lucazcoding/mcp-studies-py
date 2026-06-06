#!/usr/bin/env python3
"""
Script to fix import issues by ensuring proper virtual environment usage
"""

import sys
import os
import subprocess

def fix_imports():
    print("=== FIXING IMPORT ISSUES ===")
    
    # Check if we're in a virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment is active")
        print(f"   Virtual env path: {sys.prefix}")
        print(f"   Base Python path: {sys.base_prefix}")
    else:
        print("❌ NOT in virtual environment")
        print("   Please activate the virtual environment first:")
        print("   On Windows: venv\\Scripts\\activate")
        print("   On Unix/Mac: source venv/bin/activate")
        return False
    
    # Check Python executable path
    print(f"\nPython executable: {sys.executable}")
    
    # Check if we're using the virtual environment's Python
    expected_python_path = os.path.join(sys.prefix, 'Scripts', 'python.exe')
    if sys.executable.lower() == expected_python_path.lower():
        print("✅ Using virtual environment's Python")
    else:
        print("❌ Using system Python instead of virtual environment Python")
        print(f"   Expected: {expected_python_path}")
        print(f"   Actual: {sys.executable}")
        print("   Please reactivate the virtual environment")
        return False
    
    # Check site-packages path
    site_packages_path = None
    for path in sys.path:
        if 'site-packages' in path and sys.prefix in path:
            site_packages_path = path
            break
    
    if site_packages_path:
        print(f"✅ Virtual environment site-packages: {site_packages_path}")
    else:
        print("❌ Virtual environment site-packages not found in Python path")
        print("   This indicates a virtual environment configuration issue")
        return False
    
    # Test if packages are available
    print("\n=== TESTING PACKAGE AVAILABILITY ===")
    
    packages = [
        'universal_mcp',
        'universal_mcp_calendly',
        'universal_mcp_google_calendar', 
        'universal_mcp_outlook'
    ]
    
    all_available = True
    for package in packages:
        try:
            __import__(package)
            print(f"✅ {package} is available")
        except ImportError as e:
            print(f"❌ {package} NOT available: {e}")
            all_available = False
    
    if not all_available:
        print("\n=== TROUBLESHOOTING ===")
        print("1. Ensure packages are installed in the virtual environment:")
        print("   pip install -e providers/calendly")
        print("   pip install -e providers/google_calendar") 
        print("   pip install -e providers/outlook")
        print("   pip install universal-mcp")
        print("2. Reactivate the virtual environment")
        print("3. Check if packages are listed with: pip list | findstr universal")
        return False
    
    # Test specific imports
    print("\n=== TESTING SPECIFIC IMPORTS ===")
    
    try:
        from universal_mcp_calendly.app import CalendlyApp
        print("✅ CalendlyApp imported successfully")
    except ImportError as e:
        print(f"❌ CalendlyApp import failed: {e}")
        return False
    
    try:
        from universal_mcp_google_calendar.app import GoogleCalendarApp
        print("✅ GoogleCalendarApp imported successfully")
    except ImportError as e:
        print(f"❌ GoogleCalendarApp import failed: {e}")
        return False
        
    try:
        from universal_mcp_outlook.app import OutlookApp
        print("✅ OutlookApp imported successfully")
    except ImportError as e:
        print(f"❌ OutlookApp import failed: {e}")
        return False
        
    try:
        from universal_mcp.integrations import ApiKeyIntegration, OAuthIntegration
        print("✅ Universal MCP integrations imported successfully")
    except ImportError as e:
        print(f"❌ Universal MCP integrations import failed: {e}")
        return False
    
    print("\n✅ ALL IMPORTS WORKING CORRECTLY!")
    return True

if __name__ == "__main__":
    success = fix_imports()
    sys.exit(0 if success else 1)