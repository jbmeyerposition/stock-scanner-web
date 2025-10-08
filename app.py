from flask import Flask, render_template, request, jsonify
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.utils
import json
from datetime import datetime, timedelta
import requests
from io import StringIO
import openpyxl
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

class StockAnalyzer:
    def __init__(self):
        self.nasdaq_symbols = []
        self.nyse_symbols = []
        self.load_market_symbols()
    
    def load_market_symbols(self):
        """Load Nasdaq and NYSE stock symbols from various sources"""
        try:
            # Get Nasdaq symbols
            nasdaq_url = "https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=25&offset=0&download=true"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            # For demo purposes, we'll use a predefined list of popular stocks
            # In production, you might want to use a paid API or maintain your own database
            self.nasdaq_symbols = [
                "AAPL", "MSFT", "AMZN", "GOOGL", "GOOG", "META", "TSLA", "NVDA", "PYPL", "INTC",
                "CMCSA", "CSCO", "PEP", "ADBE", "NFLX", "AVGO", "TXN", "QCOM", "COST", "TMUS",
                "AMGN", "SBUX", "CHTR", "INTU", "AMAT", "ISRG", "AMD", "BKNG", "GILD", "MDLZ",
                "REGN", "FISV", "ADP", "VRTX", "ILMN", "LRCX", "ATVI", "BIIB", "MRNA", "ZM",
                "DOCU", "PTON", "ROKU", "SNAP", "SPOT", "SQ", "TWLO", "UBER", "LYFT", "PINS",
                "DDOG", "CRWD", "OKTA", "SNOW", "PLTR", "COIN", "HOOD", "RBLX", "U", "DASH",
                "ABNB", "RIVN", "LCID", "SOFI", "AFRM", "UPST", "OPEN", "WISH", "CLOV", "SPCE",
                "SKLZ", "DKNG", "PENN", "MGNI", "FUBO", "NKLA", "RIDE", "GOEV", "HYLN", "WKHS",
                "BLNK", "CHPT", "PLUG", "FCEL", "BE", "CLSK", "RIOT", "MARA", "EBON", "CAN",
                "BTBT", "EQOS", "HVBT", "NCTY", "PHUN", "MARK", "GREE", "SPRT", "BBIG", "PROG"
            ]
            
            self.nyse_symbols = [
                "JPM", "JNJ", "V", "PG", "UNH", "HD", "MA", "DIS", "BAC", "ADBE",
                "CRM", "NFLX", "XOM", "VZ", "KO", "PFE", "T", "ABT", "CVX", "TMO",
                "ACN", "ABBV", "NKE", "MRK", "ORCL", "LLY", "DHR", "AVGO", "WMT", "NEE",
                "BMY", "PM", "RTX", "TXN", "LOW", "QCOM", "UNP", "LIN", "AMGN", "HON",
                "SBUX", "IBM", "AMT", "SPGI", "BLK", "CAT", "AXP", "DE", "BKNG", "GILD",
                "MDLZ", "TJX", "ISRG", "CB", "MMM", "CVS", "USB", "SO", "ZTS", "CI",
                "DUK", "BDX", "SYK", "BSX", "REGN", "CL", "APD", "AON", "EQIX", "PLD",
                "ICE", "FCX", "NSC", "EMR", "ITW", "WM", "GD", "PSA", "SHW", "ECL",
                "FIS", "CME", "MCO", "TGT", "MSI", "NOC", "CCI", "WELL", "D", "PNC",
                "KLAC", "ADI", "APH", "CTAS", "EOG", "COP", "ORLY", "HUM", "DXCM", "CARR"
            ]
            
        except Exception as e:
            print(f"Error loading market symbols: {e}")
            # Fallback to basic symbols if API fails
            self.nasdaq_symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "META"]
            self.nyse_symbols = ["JPM", "JNJ", "V", "PG", "UNH"]
    
    def get_nasdaq_symbols(self, limit=100):
        """Get Nasdaq stock symbols"""
        return self.nasdaq_symbols[:limit]
    
    def get_nyse_symbols(self, limit=100):
        """Get NYSE stock symbols"""
        return self.nyse_symbols[:limit]
    
    def get_all_market_symbols(self, limit=200):
        """Get combined Nasdaq and NYSE symbols"""
        all_symbols = self.nasdaq_symbols + self.nyse_symbols
        return all_symbols[:limit]
    
    def fetch_stock_data(self, symbol, days=90):
        """Fetch stock data using yfinance"""
        try:
            stock = yf.Ticker(symbol)
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            data = stock.history(start=start_date, end=end_date)
            
            if data.empty:
                return None
                
            return data
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None
    
    def calculate_sma(self, data, window):
        """Calculate Simple Moving Average"""
        return data['Close'].rolling(window=window).mean()
    
    def detect_crossovers(self, data, sma_short, sma_long):
        """Detect SMA crossover signals"""
        signals = []
        
        for i in range(1, len(data)):
            prev_short = sma_short.iloc[i-1]
            prev_long = sma_long.iloc[i-1]
            curr_short = sma_short.iloc[i]
            curr_long = sma_long.iloc[i]
            
            # Skip if any value is NaN
            if pd.isna(prev_short) or pd.isna(prev_long) or pd.isna(curr_short) or pd.isna(curr_long):
                continue
            
            # Buy signal: short SMA crosses above long SMA
            if prev_short <= prev_long and curr_short > curr_long:
                signals.append({
                    'date': data.index[i].strftime('%Y-%m-%d'),
                    'signal': 'BUY',
                    'price': round(data['Close'].iloc[i], 2),
                    'SMA2': round(curr_short, 2),
                    'SMA12': round(curr_long, 2)
                })
            
            # Sell signal: short SMA crosses below long SMA
            elif prev_short >= prev_long and curr_short < curr_long:
                signals.append({
                    'date': data.index[i].strftime('%Y-%m-%d'),
                    'signal': 'SELL',
                    'price': round(data['Close'].iloc[i], 2),
                    'SMA2': round(curr_short, 2),
                    'SMA12': round(curr_long, 2)
                })
        
        return signals
    
    def create_chart(self, symbol, data, sma2, sma12):
        """Create Plotly chart for stock data"""
        fig = go.Figure()
        
        # Add candlestick chart
        fig.add_trace(go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name='Price'
        ))
        
        # Add SMA lines
        fig.add_trace(go.Scatter(
            x=data.index,
            y=sma2,
            mode='lines',
            name='SMA 2',
            line=dict(color='blue', width=1.5)
        ))
        
        fig.add_trace(go.Scatter(
            x=data.index,
            y=sma12,
            mode='lines',
            name='SMA 12',
            line=dict(color='red', width=1.5)
        ))
        
        # Update layout for dark theme
        fig.update_layout(
            title=f'{symbol} Stock Analysis',
            xaxis_title='Date',
            yaxis_title='Price ($)',
            height=500,
            template='plotly_dark',
            showlegend=True
        )
        
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    def analyze_stock(self, symbol, days=90):
        """Analyze a single stock"""
        data = self.fetch_stock_data(symbol, days)
        
        if data is None or data.empty:
            return {'symbol': symbol, 'error': f'No data available for {symbol}'}
        
        # Calculate SMAs
        sma2 = self.calculate_sma(data, 2)
        sma12 = self.calculate_sma(data, 12)
        
        # Detect crossovers
        signals = self.detect_crossovers(data, sma2, sma12)
        
        # Create chart
        chart = self.create_chart(symbol, data, sma2, sma12)
        
        return {
            'symbol': symbol,
            'signals': signals,
            'chart': chart
        }
    
    def process_excel_file(self, file_path):
        """Process Excel file and extract stock symbols"""
        try:
            # Try to read as Excel first
            try:
                df = pd.read_excel(file_path)
            except:
                # If Excel fails, try CSV
                df = pd.read_csv(file_path)
            
            # Look for symbol columns
            symbol_columns = ['Symbol', 'Ticker', 'symbol', 'ticker', 'SYMBOL', 'TICKER']
            symbol_column = None
            
            for col in symbol_columns:
                if col in df.columns:
                    symbol_column = col
                    break
            
            if symbol_column is None:
                return None, "No 'Symbol' or 'Ticker' column found in file"
            
            symbols = df[symbol_column].dropna().astype(str).str.upper().tolist()
            return symbols, None
            
        except Exception as e:
            return None, f"Error processing file: {str(e)}"

# Initialize analyzer
analyzer = StockAnalyzer()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        symbols_input = data.get('symbols', '').strip()
        days = int(data.get('days', 90))
        
        # Parse symbols from input
        if symbols_input:
            symbols = [s.strip().upper() for s in symbols_input.split(',') if s.strip()]
        else:
            symbols = []
        
        # Handle market scanning
        market_type = data.get('market_type')
        if market_type == 'nasdaq':
            symbols = analyzer.get_nasdaq_symbols(100)
        elif market_type == 'nyse':
            symbols = analyzer.get_nyse_symbols(100)
        elif market_type == 'all':
            symbols = analyzer.get_all_market_symbols(200)
        
        if not symbols:
            return jsonify({'error': 'No symbols provided'}), 400
        
        results = []
        for symbol in symbols:
            result = analyzer.analyze_stock(symbol, days)
            results.append(result)
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/upload_excel', methods=['POST'])
def upload_excel():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file:
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            symbols, error = analyzer.process_excel_file(file_path)
            
            # Clean up uploaded file
            os.remove(file_path)
            
            if error:
                return jsonify({'error': error}), 400
            
            return jsonify({'symbols': symbols})
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/market_symbols/<market>')
def get_market_symbols(market):
    try:
        if market == 'nasdaq':
            symbols = analyzer.get_nasdaq_symbols(100)
        elif market == 'nyse':
            symbols = analyzer.get_nyse_symbols(100)
        elif market == 'all':
            symbols = analyzer.get_all_market_symbols(200)
        else:
            return jsonify({'error': 'Invalid market type'}), 400
        
        return jsonify({'symbols': symbols})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)