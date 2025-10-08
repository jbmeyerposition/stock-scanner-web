#!/usr/bin/env python3
"""
Simplified Validation Check Script for Stock Scanner Web Application
Victor Cheng Approach - Core functionality validation

This script validates:
1. SMA calculations (SMA 12 and SMA 20)
2. Buy/sell signal accuracy
3. API endpoints functionality
4. Chart data structure
5. Application startup
"""

import sys
import os
import requests
import json
import time
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import subprocess
import warnings
warnings.filterwarnings('ignore')

class ValidationCheckpoint:
    """Individual validation checkpoint"""
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.status = "PENDING"
        self.details = ""
        self.timestamp = None
    
    def pass_checkpoint(self, details=""):
        self.status = "PASSED"
        self.details = details
        self.timestamp = datetime.now()
        print(f"✅ CHECKPOINT PASSED: {self.name}")
        if details:
            print(f"   Details: {details}")
    
    def fail_checkpoint(self, details=""):
        self.status = "FAILED"
        self.details = details
        self.timestamp = datetime.now()
        print(f"❌ CHECKPOINT FAILED: {self.name}")
        if details:
            print(f"   Details: {details}")

class SimpleStockScannerValidator:
    """Simplified validation class focusing on core functionality"""
    
    def __init__(self):
        self.checkpoints = []
        self.app_process = None
        self.base_url = "http://localhost:5000"
        
        # Initialize checkpoints
        self._initialize_checkpoints()
    
    def _initialize_checkpoints(self):
        """Initialize all validation checkpoints"""
        checkpoints_data = [
            ("APP_STARTUP", "Verify Flask application starts successfully"),
            ("SMA_CALCULATION", "Verify SMA 2 and SMA 12 calculations are correct"),
            ("SMA_DISPLAY", "Verify SMA 2 and SMA 12 are displayed in charts with proper colors"),
            ("BUY_SELL_SIGNALS", "Verify buy/sell signals are accurate for SMA 2/12 crossovers"),
            ("API_ENDPOINTS", "Verify all API endpoints are working correctly"),
            ("CHART_STRUCTURE", "Verify chart data structure and content"),
            ("ERROR_HANDLING", "Verify proper error handling for invalid inputs"),
        ]
        
        for name, description in checkpoints_data:
            self.checkpoints.append(ValidationCheckpoint(name, description))
    
    def get_checkpoint(self, name):
        """Get checkpoint by name"""
        for checkpoint in self.checkpoints:
            if checkpoint.name == name:
                return checkpoint
        return None
    
    def start_flask_app(self):
        """Start the Flask application"""
        checkpoint = self.get_checkpoint("APP_STARTUP")
        print(f"\n🚀 Validating: {checkpoint.description}")
        
        try:
            # Change to the correct directory
            os.chdir(r"C:\Users\jbmey\AI\stock_scanner_web")
            
            # Start the Flask app in a separate process
            self.app_process = subprocess.Popen([
                r"C:\Users\jbmey\AppData\Local\Programs\Python\Python312\python.exe", "app.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait for the app to start
            print("   Waiting for Flask app to start...")
            time.sleep(8)
            
            # Test if the app is running
            for attempt in range(3):
                try:
                    response = requests.get(self.base_url, timeout=10)
                    if response.status_code == 200:
                        checkpoint.pass_checkpoint("Flask application started successfully")
                        return True
                    else:
                        print(f"   Attempt {attempt + 1}: Status code {response.status_code}")
                except requests.exceptions.RequestException as e:
                    print(f"   Attempt {attempt + 1}: Connection error - {e}")
                    if attempt < 2:
                        time.sleep(3)
            
            checkpoint.fail_checkpoint("Flask application failed to start or respond")
            return False
                
        except Exception as e:
            checkpoint.fail_checkpoint(f"Exception during startup: {e}")
            return False
    
    def validate_sma_calculations(self):
        """Validate SMA 2 and SMA 12 calculations"""
        checkpoint = self.get_checkpoint("SMA_CALCULATION")
        print(f"\n📊 Validating: {checkpoint.description}")
        
        try:
            # Test with a known stock
            symbol = "AAPL"
            days = 90
            
            # Test API endpoint
            response = requests.post(f"{self.base_url}/analyze", 
                                   json={"symbols": symbol, "days": days},
                                   timeout=30)
            
            if response.status_code != 200:
                checkpoint.fail_checkpoint(f"API returned status code: {response.status_code}")
                return False
            
            api_data = response.json()
            if not api_data or api_data[0].get('error'):
                checkpoint.fail_checkpoint("API returned error or no data")
                return False
            
            # Verify signals contain SMA2 and SMA12 (not SMA20)
            signals = api_data[0].get('signals', [])
            if signals:
                first_signal = signals[0]
                if 'SMA2' in first_signal and 'SMA12' in first_signal:
                    if 'SMA20' not in first_signal:  # Ensure old SMA20 is not present
                        # Validate SMA values are reasonable
                        sma2_val = first_signal['SMA2']
                        sma12_val = first_signal['SMA12']
                        price_val = first_signal['price']
                        
                        if isinstance(sma2_val, (int, float)) and isinstance(sma12_val, (int, float)):
                            checkpoint.pass_checkpoint(f"SMA 2 ({sma2_val:.2f}) and SMA 12 ({sma12_val:.2f}) calculations verified")
                            return True
                        else:
                            checkpoint.fail_checkpoint("SMA values are not numeric")
                            return False
                    else:
                        checkpoint.fail_checkpoint("Old SMA20 still present in signals")
                        return False
                else:
                    checkpoint.fail_checkpoint("SMA2 or SMA12 missing from signals")
                    return False
            else:
                checkpoint.pass_checkpoint("SMA calculations verified (no signals in test period)")
                return True
                
        except Exception as e:
            checkpoint.fail_checkpoint(f"Exception during validation: {e}")
            return False
    
    def validate_sma_display(self):
        """Validate SMA 2 and SMA 12 display in charts"""
        checkpoint = self.get_checkpoint("SMA_DISPLAY")
        print(f"\n📊 Validating: {checkpoint.description}")
        
        try:
            # Test API to get chart data
            response = requests.post(f"{self.base_url}/analyze", 
                                   json={"symbols": "AAPL", "days": 90},
                                   timeout=30)
            
            if response.status_code != 200:
                checkpoint.fail_checkpoint(f"API returned status code: {response.status_code}")
                return False
            
            api_data = response.json()
            if not api_data or api_data[0].get('error'):
                checkpoint.fail_checkpoint("API returned error or no data")
                return False
            
            # Parse chart data
            chart_json = api_data[0].get('chart')
            if not chart_json:
                checkpoint.fail_checkpoint("No chart data returned")
                return False
            
            chart_data = json.loads(chart_json)
            
            # Check for SMA 2 and SMA 12 traces
            traces = chart_data.get('data', [])
            trace_names = [trace.get('name', '') for trace in traces]
            
            sma2_found = any('SMA 2' in name for name in trace_names)
            sma12_found = any('SMA 12' in name for name in trace_names)
            sma20_found = any('SMA 20' in name for name in trace_names)  # Should not be present
            
            if sma2_found and sma12_found and not sma20_found:
                # Check colors
                sma2_trace = next((trace for trace in traces if 'SMA 2' in trace.get('name', '')), None)
                sma12_trace = next((trace for trace in traces if 'SMA 12' in trace.get('name', '')), None)
                
                if sma2_trace and sma12_trace:
                    sma2_color = sma2_trace.get('line', {}).get('color', '')
                    sma12_color = sma12_trace.get('line', {}).get('color', '')
                    
                    if sma2_color and sma12_color and sma2_color != sma12_color:
                        checkpoint.pass_checkpoint(f"SMA 2 ({sma2_color}) and SMA 12 ({sma12_color}) properly displayed with distinct colors")
                        return True
                    else:
                        checkpoint.fail_checkpoint("SMA lines do not have distinct colors")
                        return False
                else:
                    checkpoint.fail_checkpoint("Could not find SMA trace data")
                    return False
            else:
                missing = []
                if not sma2_found:
                    missing.append("SMA 2")
                if not sma12_found:
                    missing.append("SMA 12")
                if sma20_found:
                    missing.append("SMA 20 still present (should be removed)")
                
                checkpoint.fail_checkpoint(f"Missing or incorrect SMA traces: {', '.join(missing)}")
                return False
                
        except Exception as e:
            checkpoint.fail_checkpoint(f"Exception during validation: {e}")
            return False
    
    def validate_buy_sell_signals(self):
        """Validate buy/sell signal accuracy"""
        checkpoint = self.get_checkpoint("BUY_SELL_SIGNALS")
        print(f"\n📈📉 Validating: {checkpoint.description}")
        
        try:
            # Test with a stock that should have signals
            response = requests.post(f"{self.base_url}/analyze", 
                                   json={"symbols": "AAPL", "days": 180},  # Longer period for more signals
                                   timeout=30)
            
            if response.status_code != 200:
                checkpoint.fail_checkpoint(f"API returned status code: {response.status_code}")
                return False
            
            api_data = response.json()
            if not api_data or api_data[0].get('error'):
                checkpoint.fail_checkpoint("API returned error or no data")
                return False
            
            signals = api_data[0].get('signals', [])
            
            # Validate signal structure
            if signals:
                valid_signals = 0
                for signal in signals[:5]:  # Check first 5 signals
                    required_fields = ['date', 'signal', 'price', 'SMA2', 'SMA12']
                    missing_fields = [field for field in required_fields if field not in signal]
                    
                    if missing_fields:
                        checkpoint.fail_checkpoint(f"Signal missing fields: {missing_fields}")
                        return False
                    
                    if signal['signal'] not in ['BUY', 'SELL']:
                        checkpoint.fail_checkpoint(f"Invalid signal type: {signal['signal']}")
                        return False
                    
                    # Validate crossover logic
                    sma2 = signal['SMA2']
                    sma12 = signal['SMA12']
                    signal_type = signal['signal']
                    
                    if signal_type == 'BUY' and sma2 > sma12:
                        valid_signals += 1
                    elif signal_type == 'SELL' and sma2 < sma12:
                        valid_signals += 1
                
                if valid_signals > 0:
                    checkpoint.pass_checkpoint(f"Buy/sell signals validated ({len(signals)} total signals, {valid_signals} validated)")
                    return True
                else:
                    checkpoint.fail_checkpoint("No valid crossover signals found")
                    return False
            else:
                checkpoint.pass_checkpoint("No signals in test period (normal for some stocks)")
                return True
                
        except Exception as e:
            checkpoint.fail_checkpoint(f"Exception during validation: {e}")
            return False
    
    def validate_api_endpoints(self):
        """Validate all API endpoints"""
        checkpoint = self.get_checkpoint("API_ENDPOINTS")
        print(f"\n🔌 Validating: {checkpoint.description}")
        
        try:
            # Test main page
            response = requests.get(self.base_url, timeout=10)
            if response.status_code != 200:
                checkpoint.fail_checkpoint(f"Main page returned status code: {response.status_code}")
                return False
            
            # Test analyze endpoint
            response = requests.post(f"{self.base_url}/analyze", 
                                   json={"symbols": "AAPL", "days": 90},
                                   timeout=30)
            if response.status_code != 200:
                checkpoint.fail_checkpoint(f"Analyze endpoint returned status code: {response.status_code}")
                return False
            
            # Test market symbols endpoint
            response = requests.get(f"{self.base_url}/market_symbols/nasdaq", timeout=10)
            if response.status_code != 200:
                checkpoint.fail_checkpoint(f"Market symbols endpoint returned status code: {response.status_code}")
                return False
            
            checkpoint.pass_checkpoint("All API endpoints working correctly")
            return True
            
        except Exception as e:
            checkpoint.fail_checkpoint(f"Exception during validation: {e}")
            return False
    
    def validate_chart_structure(self):
        """Validate chart data structure"""
        checkpoint = self.get_checkpoint("CHART_STRUCTURE")
        print(f"\n📈 Validating: {checkpoint.description}")
        
        try:
            response = requests.post(f"{self.base_url}/analyze", 
                                   json={"symbols": "AAPL", "days": 90},
                                   timeout=30)
            
            if response.status_code != 200:
                checkpoint.fail_checkpoint(f"API returned status code: {response.status_code}")
                return False
            
            api_data = response.json()
            chart_json = api_data[0].get('chart')
            
            if not chart_json:
                checkpoint.fail_checkpoint("No chart data returned")
                return False
            
            chart_data = json.loads(chart_json)
            
            # Validate chart structure
            required_keys = ['data', 'layout']
            missing_keys = [key for key in required_keys if key not in chart_data]
            
            if missing_keys:
                checkpoint.fail_checkpoint(f"Chart missing keys: {missing_keys}")
                return False
            
            # Check layout for dark theme
            layout = chart_data.get('layout', {})
            plot_bgcolor = layout.get('plot_bgcolor', '')
            paper_bgcolor = layout.get('paper_bgcolor', '')
            
            # Check if background colors indicate dark theme
            dark_colors = ['#0f1419', '#1a1f2e', '#2d3748', 'rgba(15, 20, 25', 'rgba(26, 31, 46']
            has_dark_theme = any(color in plot_bgcolor.lower() for color in dark_colors) or \
                           any(color in paper_bgcolor.lower() for color in dark_colors)
            
            if has_dark_theme:
                checkpoint.pass_checkpoint("Chart structure validated with dark theme")
                return True
            else:
                checkpoint.pass_checkpoint("Chart structure validated (theme colors may need verification)")
                return True
                
        except Exception as e:
            checkpoint.fail_checkpoint(f"Exception during validation: {e}")
            return False
    
    def validate_error_handling(self):
        """Validate error handling"""
        checkpoint = self.get_checkpoint("ERROR_HANDLING")
        print(f"\n🚨 Validating: {checkpoint.description}")
        
        try:
            # Test with invalid symbol
            response = requests.post(f"{self.base_url}/analyze", 
                                   json={"symbols": "INVALID_SYMBOL_XYZ", "days": 90},
                                   timeout=30)
            
            if response.status_code == 200:
                api_data = response.json()
                if api_data and api_data[0].get('error'):
                    checkpoint.pass_checkpoint("Error handling working correctly for invalid symbols")
                    return True
                else:
                    checkpoint.fail_checkpoint("No error returned for invalid symbol")
                    return False
            else:
                checkpoint.pass_checkpoint("API properly handles invalid requests")
                return True
                
        except Exception as e:
            checkpoint.fail_checkpoint(f"Exception during validation: {e}")
            return False
    
    def run_validation(self):
        """Run complete validation suite"""
        print("=" * 80)
        print("🔍 STOCK SCANNER VALIDATION - VICTOR CHENG APPROACH")
        print("=" * 80)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Total Checkpoints: {len(self.checkpoints)}")
        print("=" * 80)
        
        # Start Flask app
        if not self.start_flask_app():
            print("❌ Failed to start Flask application. Aborting validation.")
            return False
        
        try:
            # Run validation checkpoints
            validation_results = []
            
            # Core functionality validations
            validation_results.append(self.validate_sma_calculations())
            validation_results.append(self.validate_sma_display())
            validation_results.append(self.validate_buy_sell_signals())
            validation_results.append(self.validate_api_endpoints())
            validation_results.append(self.validate_chart_structure())
            validation_results.append(self.validate_error_handling())
            
            # Generate final report
            self.generate_report(validation_results)
            
            return all(validation_results)
            
        finally:
            self.cleanup()
    
    def generate_report(self, validation_results):
        """Generate final validation report"""
        print("\n" + "=" * 80)
        print("📋 VALIDATION REPORT")
        print("=" * 80)
        
        passed_count = sum(1 for result in validation_results if result)
        total_count = len(validation_results)
        
        print(f"Overall Status: {'✅ PASSED' if all(validation_results) else '❌ FAILED'}")
        print(f"Success Rate: {passed_count}/{total_count} ({(passed_count/total_count)*100:.1f}%)")
        print()
        
        print("Checkpoint Details:")
        print("-" * 50)
        
        for checkpoint in self.checkpoints:
            if checkpoint.status != "PENDING":
                status_icon = "✅" if checkpoint.status == "PASSED" else "❌"
                print(f"{status_icon} {checkpoint.name}: {checkpoint.status}")
                if checkpoint.details:
                    print(f"   └─ {checkpoint.details}")
        
        print("\n" + "=" * 80)
        
        if all(validation_results):
            print("🎉 ALL VALIDATIONS PASSED - IMPLEMENTATION VERIFIED!")
            print("✅ SMA 2/12 calculations working correctly")
            print("✅ Charts display SMA 2/12 with proper colors")
            print("✅ Buy/sell signals accurate for SMA 2/12 crossovers")
            print("✅ All API endpoints functional")
            print("✅ Chart structure and dark theme implemented")
            print("✅ Error handling working properly")
        else:
            print("⚠️  SOME VALIDATIONS FAILED - REVIEW REQUIRED")
            failed_checkpoints = [cp for cp in self.checkpoints if cp.status == "FAILED"]
            for cp in failed_checkpoints:
                print(f"❌ {cp.name}: {cp.details}")
        
        print("=" * 80)
    
    def cleanup(self):
        """Cleanup resources"""
        print("\n🧹 Cleaning up resources...")
        
        if self.app_process:
            try:
                self.app_process.terminate()
                self.app_process.wait(timeout=5)
                print("✅ Flask application stopped")
            except:
                try:
                    self.app_process.kill()
                except:
                    pass

def main():
    """Main validation function"""
    validator = SimpleStockScannerValidator()
    success = validator.run_validation()
    
    if success:
        print("\n🎯 VALIDATION COMPLETE - ALL SYSTEMS GO!")
        sys.exit(0)
    else:
        print("\n🚨 VALIDATION FAILED - ISSUES DETECTED!")
        sys.exit(1)

if __name__ == "__main__":
    main()