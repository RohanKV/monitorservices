#!/usr/bin/env python3
"""
Quick test script to verify the setup is working correctly
"""

import sys

def test_imports():
    """Test that all required packages can be imported"""
    print("Testing imports...")
    
    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        import flask_cors
        print("✅ Flask-CORS imported successfully")
    except ImportError as e:
        print(f"❌ Flask-CORS import failed: {e}")
        return False
    
    try:
        import aiohttp
        print("✅ aiohttp imported successfully")
    except ImportError as e:
        print(f"❌ aiohttp import failed: {e}")
        return False
    
    try:
        import asyncio
        print("✅ asyncio imported successfully")
    except ImportError as e:
        print(f"❌ asyncio import failed: {e}")
        return False
    
    try:
        import requests
        print("✅ requests imported successfully")
    except ImportError as e:
        print(f"❌ requests import failed: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv imported successfully")
    except ImportError as e:
        print(f"❌ python-dotenv import failed: {e}")
        return False
    
    return True

def test_app_structure():
    """Test that the app structure is correct"""
    print("\nTesting app structure...")
    
    try:
        from app import create_app
        print("✅ Flask app factory imported successfully")
    except ImportError as e:
        print(f"❌ Flask app import failed: {e}")
        return False
    
    try:
        from app.monitor import OpenAIStatusTracker, MultiServiceStatusTracker
        print("✅ Monitor classes imported successfully")
    except ImportError as e:
        print(f"❌ Monitor import failed: {e}")
        return False
    
    try:
        app = create_app()
        print("✅ Flask app created successfully")
        
        # Test that routes are registered
        routes = [str(rule) for rule in app.url_map.iter_rules()]
        if '/api/health' in routes:
            print("✅ API routes registered successfully")
        else:
            print("❌ API routes not found")
            return False
            
    except Exception as e:
        print(f"❌ App creation failed: {e}")
        return False
    
    return True

def test_monitor():
    """Test that the monitor can be instantiated"""
    print("\nTesting monitor...")
    
    try:
        from app.monitor import OpenAIStatusTracker
        tracker = OpenAIStatusTracker()
        print("✅ OpenAIStatusTracker instantiated successfully")
        print(f"   - Monitoring URL: {tracker.status_url}")
    except Exception as e:
        print(f"❌ Monitor instantiation failed: {e}")
        return False
    
    try:
        from app.monitor import MultiServiceStatusTracker
        tracker = MultiServiceStatusTracker()
        print("✅ MultiServiceStatusTracker instantiated successfully")
        print(f"   - Monitoring {len(tracker.services)} services")
    except Exception as e:
        print(f"❌ Multi-service monitor instantiation failed: {e}")
        return False
    
    return True

def main():
    print("="*60)
    print("OpenAI Status Monitor - Setup Test")
    print("="*60)
    print()
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("App Structure", test_app_structure()))
    results.append(("Monitor", test_monitor()))
    
    print("\n" + "="*60)
    print("Test Results Summary")
    print("="*60)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("="*60)
    
    if all_passed:
        print("\n🎉 All tests passed! Your setup is ready to use.")
        print("\nNext steps:")
        print("1. Create a .env file (copy from .env.example)")
        print("2. Run: python run.py")
        print("3. Visit: http://localhost:5000/api/health")
        return 0
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        print("\nMake sure you've run: pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())

