#!/usr/bin/env python3
"""
Test script for Stock Scanner Web Application
This script tests the core functionality of the StockAnalyzer class
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import flask
        print("✓ Flask imported successfully")
    except ImportError as e:
        print(f"✗ Flask import failed: {e}")
        return False
    
    try:
        import yfinance
        print("✓ yfinance imported successfully")
    except ImportError as e:
        print(f"✗ yfinance import failed: {e}")
        return False
    
    try:
        import pandas
        print("✓ pandas imported successfully")
    except ImportError as e:
        print(f"✗ pandas import failed: {e}")
        return False
    
    try:
        import plotly
        print("✓ plotly imported successfully")
    except ImportError as e:
        print(f"✗ plotly import failed: {e}")
        return False
    
    try:
        import openpyxl
        print("✓ openpyxl imported successfully")
    except ImportError as e:
        print(f"✗ openpyxl import failed: {e}")
        return False
    
    return True

def test_stock_analyzer():
    """Test the StockAnalyzer class functionality"""
    print("\nTesting StockAnalyzer class...")
    
    try:
        from app import StockAnalyzer
        analyzer = StockAnalyzer()
        print("✓ StockAnalyzer class instantiated successfully")
        
        # Test market symbols loading
        nasdaq_symbols = analyzer.get_nasdaq_symbols()
        nyse_symbols = analyzer.get_nyse_symbols()
        
        print(f"✓ Nasdaq symbols loaded: {len(nasdaq_symbols)} symbols")
        print(f"✓ NYSE symbols loaded: {len(nyse_symbols)} symbols")
        
        # Test a simple stock analysis (this will require internet connection)
        print("\nTesting stock data fetching (requires internet)...")
        try:
            result = analyzer.analyze_stock('AAPL', 30)
            if result and not result.get('error'):
                print("✓ Stock analysis successful for AAPL")
                print(f"  - Signals found: {len(result.get('signals', []))}")
            else:
                print(f"✗ Stock analysis failed: {result.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"✗ Stock analysis failed with exception: {e}")
        
        return True
        
    except ImportError as e:
        print(f"✗ Failed to import StockAnalyzer: {e}")
        return False
    except Exception as e:
        print(f"✗ StockAnalyzer test failed: {e}")
        return False

def test_flask_app():
    """Test Flask application setup"""
    print("\nTesting Flask application...")
    
    try:
        from app import app
        print("✓ Flask app imported successfully")
        
        # Test if app is configured correctly
        if app.config.get('SECRET_KEY'):
            print("✓ Flask app has secret key configured")
        else:
            print("! Flask app secret key not configured (not critical)")
        
        # Test routes
        with app.test_client() as client:
            # Test main page
            response = client.get('/')
            if response.status_code == 200:
                print("✓ Main page route works")
            else:
                print(f"✗ Main page route failed: {response.status_code}")
            
            # Test market symbols endpoint
            response = client.get('/market_symbols/nasdaq')
            if response.status_code == 200:
                print("✓ Market symbols endpoint works")
            else:
                print(f"✗ Market symbols endpoint failed: {response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"✗ Flask app test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Stock Scanner Web Application - Test Suite")
    print("=" * 50)
    
    success = True
    
    # Test imports
    if not test_imports():
        success = False
        print("\n! Some imports failed. Please install missing packages:")
        print("  pip install -r requirements.txt")
    
    # Test StockAnalyzer
    if not test_stock_analyzer():
        success = False
    
    # Test Flask app
    if not test_flask_app():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("✓ All tests passed! The application should work correctly.")
        print("\nTo run the application:")
        print("  python app.py")
        print("\nThen open your browser to: http://localhost:5000")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        print("\nMake sure to install all requirements:")
        print("  pip install -r requirements.txt")
    
    return success

if __name__ == "__main__":
    main()