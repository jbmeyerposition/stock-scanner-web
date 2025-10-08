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
    
    def get_stock_comprehensive_data(self, symbol):
        """Get comprehensive stock data including price, SMA, signals, and financial ratios"""
        try:
            stock = yf.Ticker(symbol)
            
            # Get historical data for SMA calculations
            data = self.fetch_stock_data(symbol, days=30)
            if data is None or data.empty:
                return None
            
            # Calculate SMAs
            sma_2 = self.calculate_sma(data, 2)
            sma_12 = self.calculate_sma(data, 12)
            
            # Get latest values
            latest_price = round(data['Close'].iloc[-1], 2)
            latest_sma_2 = round(sma_2.iloc[-1], 2) if not pd.isna(sma_2.iloc[-1]) else 'N/A'
            latest_sma_12 = round(sma_12.iloc[-1], 2) if not pd.isna(sma_12.iloc[-1]) else 'N/A'
            
            # Determine current signal based on latest SMA values
            current_signal = 'HOLD'
            if not pd.isna(sma_2.iloc[-1]) and not pd.isna(sma_12.iloc[-1]):
                if sma_2.iloc[-1] > sma_12.iloc[-1]:
                    current_signal = 'BUY'
                else:
                    current_signal = 'SELL'
            
            # Get stock info for financial ratios
            info = stock.info
            pe_ratio = info.get('trailingPE', 'N/A')
            pb_ratio = info.get('priceToBook', 'N/A')
            
            # Format ratios
            if pe_ratio != 'N/A' and pe_ratio is not None:
                pe_ratio = round(pe_ratio, 2)
            if pb_ratio != 'N/A' and pb_ratio is not None:
                pb_ratio = round(pb_ratio, 2)
            
            return {
                'symbol': symbol,
                'name': info.get('longName', symbol),
                'price': latest_price,
                'signal': current_signal,
                'sma_2': latest_sma_2,
                'sma_12': latest_sma_12,
                'pe_ratio': pe_ratio,
                'pb_ratio': pb_ratio
            }
            
        except Exception as e:
            print(f"Error getting comprehensive data for {symbol}: {e}")
            return None
    
    def create_chart(self, symbol, data, sma2, sma12):
        """Create a professional financial chart with modern design and enhanced visual elements"""
        # Professional color scheme inspired by Bloomberg Terminal and TradingView
        colors = {
            'background': 'linear-gradient(135deg, #0f1419 0%, #1a1f2e 100%)',
            'paper': '#0f1419',          # Dark navy background
            'grid_major': 'rgba(255, 255, 255, 0.08)',  # Subtle major grid
            'grid_minor': 'rgba(255, 255, 255, 0.03)',  # Very subtle minor grid
            'text_primary': '#E8E9EA',   # Light gray text
            'text_secondary': '#9CA3AF', # Medium gray text
            'accent': '#3B82F6',         # Professional blue
            'stock_price': '#F59E0B',    # Professional amber/gold
            'sma2': '#10B981',          # Professional emerald green
            'sma12': '#8B5CF6',         # Professional purple
            'buy_signal': '#059669',     # Dark green
            'sell_signal': '#DC2626',    # Professional red
            'border': 'rgba(255, 255, 255, 0.1)',
            'volume_bg': 'rgba(59, 130, 246, 0.1)'  # Light blue for volume
        }
        
        fig = go.Figure()
        
        # Add volume bars as background (if volume data exists)
        if 'Volume' in data.columns:
            # Normalize volume for background display
            max_price = data['Close'].max()
            min_price = data['Close'].min()
            price_range = max_price - min_price
            volume_normalized = (data['Volume'] / data['Volume'].max()) * (price_range * 0.3) + min_price
            
            fig.add_trace(go.Bar(
                x=data.index,
                y=volume_normalized,
                name='Volume',
                marker=dict(
                    color=colors['volume_bg'],
                    opacity=0.3
                ),
                yaxis='y2',
                showlegend=False,
                hoverinfo='skip'
            ))
        
        # 1. Stock Price Line - Professional styling with gradient effect
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data['Close'],
            mode='lines',
            name='Stock Price',
            line=dict(
                color=colors['stock_price'], 
                width=3,
                shape='spline',
                smoothing=0.3
            ),
            fill='tonexty' if len(fig.data) > 0 else None,
            fillcolor='rgba(245, 158, 11, 0.1)',
            hovertemplate='<b>%{fullData.name}</b><br>' +
                         'Date: %{x|%b %d, %Y}<br>' +
                         'Price: $%{y:,.2f}<br>' +
                         '<extra></extra>',
            showlegend=True,
            visible=True
        ))
        
        # 2. SMA 2 Line - Fast moving average with professional styling
        fig.add_trace(go.Scatter(
            x=data.index,
            y=sma2,
            mode='lines',
            name='SMA 2 (Fast)',
            line=dict(
                color=colors['sma2'], 
                width=2,
                dash='solid',
                shape='spline',
                smoothing=0.2
            ),
            hovertemplate='<b>SMA 2 (Fast)</b><br>' +
                         'Date: %{x|%b %d, %Y}<br>' +
                         'Value: $%{y:,.2f}<br>' +
                         '<extra></extra>',
            showlegend=True,
            visible=True
        ))
        
        # 3. SMA 12 Line - Slow moving average with professional styling
        fig.add_trace(go.Scatter(
            x=data.index,
            y=sma12,
            mode='lines',
            name='SMA 12 (Slow)',
            line=dict(
                color=colors['sma12'], 
                width=2,
                dash='solid',
                shape='spline',
                smoothing=0.2
            ),
            hovertemplate='<b>SMA 12 (Slow)</b><br>' +
                         'Date: %{x|%b %d, %Y}<br>' +
                         'Value: $%{y:,.2f}<br>' +
                         '<extra></extra>',
            showlegend=True,
            visible=True
        ))
        
        # Detect and add buy/sell signals with enhanced professional styling
        signals = self.detect_crossovers(data, sma2, sma12)
        
        # 4. Buy/Sell Signals - Professional markers with enhanced visibility
        if signals:
            buy_dates = [pd.to_datetime(s['date']) for s in signals if s['signal'] == 'BUY']
            buy_prices = [s['price'] for s in signals if s['signal'] == 'BUY']
            sell_dates = [pd.to_datetime(s['date']) for s in signals if s['signal'] == 'SELL']
            sell_prices = [s['price'] for s in signals if s['signal'] == 'SELL']
            
            # Buy signals - Professional green arrows
            if buy_dates:
                fig.add_trace(go.Scatter(
                    x=buy_dates,
                    y=buy_prices,
                    mode='markers',
                    name='Buy Signals',
                    marker=dict(
                        symbol='triangle-up',
                        size=16,
                        color=colors['buy_signal'],
                        line=dict(width=2, color=colors['text_primary']),
                        opacity=0.9
                    ),
                    hovertemplate='<b>🚀 BUY SIGNAL</b><br>' +
                                 'Date: %{x|%b %d, %Y}<br>' +
                                 'Price: $%{y:,.2f}<br>' +
                                 'Signal: SMA 2 crosses above SMA 12<br>' +
                                 '<extra></extra>',
                    showlegend=True
                ))
            
            # Sell signals - Professional red arrows
            if sell_dates:
                fig.add_trace(go.Scatter(
                    x=sell_dates,
                    y=sell_prices,
                    mode='markers',
                    name='Sell Signals',
                    marker=dict(
                        symbol='triangle-down',
                        size=16,
                        color=colors['sell_signal'],
                        line=dict(width=2, color=colors['text_primary']),
                        opacity=0.9
                    ),
                    hovertemplate='<b>📉 SELL SIGNAL</b><br>' +
                                 'Date: %{x|%b %d, %Y}<br>' +
                                 'Price: $%{y:,.2f}<br>' +
                                 'Signal: SMA 2 crosses below SMA 12<br>' +
                                 '<extra></extra>',
                    showlegend=True
                ))
        
        # 5. Professional Layout Design with modern styling
        fig.update_layout(
            # Title with professional styling
            title=dict(
                text=f'{symbol} | SMA 2/12 Crossover Analysis',
                font=dict(
                    size=28, 
                    color=colors['text_primary'], 
                    family='Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
                    weight='bold'
                ),
                x=0.5,
                xanchor='center',
                pad=dict(t=30, b=20)
            ),
            
            # Professional background with gradient effect
            plot_bgcolor=colors['paper'],
            paper_bgcolor=colors['paper'],
            
            # Typography
            font=dict(
                color=colors['text_secondary'], 
                family='Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
                size=13
            ),
            
            # Responsive design
            autosize=True,
            height=600,
            
            # Professional X-axis styling
            xaxis=dict(
                title=dict(
                    text='Trading Timeline',
                    font=dict(size=16, color=colors['text_primary'], weight=600)
                ),
                gridcolor=colors['grid_major'],
                gridwidth=1,
                showgrid=True,
                zeroline=False,
                linecolor=colors['border'],
                linewidth=1,
                tickformat='%b %Y',
                tickfont=dict(size=12, color=colors['text_secondary']),
                rangeslider=dict(visible=False),
                type='date',
                showspikes=True,
                spikecolor=colors['accent'],
                spikesnap="cursor",
                spikemode="across",
                spikethickness=1,
                spikedash="solid",
                mirror=True,
                rangeselector=dict(
                    buttons=list([
                        dict(count=7, label="7D", step="day", stepmode="backward"),
                        dict(count=30, label="1M", step="day", stepmode="backward"),
                        dict(count=90, label="3M", step="day", stepmode="backward"),
                        dict(count=180, label="6M", step="day", stepmode="backward"),
                        dict(count=365, label="1Y", step="day", stepmode="backward"),
                        dict(step="all", label="All")
                    ]),
                    bgcolor=colors['paper'],
                    bordercolor=colors['border'],
                    borderwidth=1,
                    font=dict(color=colors['text_secondary'], size=11),
                    x=0,
                    y=1.02,
                    xanchor='left',
                    yanchor='bottom'
                )
            ),
            
            # Professional Y-axis styling
            yaxis=dict(
                title=dict(
                    text='Price (USD)',
                    font=dict(size=16, color=colors['text_primary'], weight=600)
                ),
                gridcolor=colors['grid_major'],
                gridwidth=1,
                showgrid=True,
                zeroline=False,
                linecolor=colors['border'],
                linewidth=1,
                tickformat='$,.2f',
                tickfont=dict(size=12, color=colors['text_secondary']),
                fixedrange=False,
                showspikes=True,
                spikecolor=colors['accent'],
                spikesnap="cursor",
                spikemode="across",
                spikethickness=1,
                spikedash="solid",
                mirror=True,
                side='left'
            ),
            
            # Volume axis (if volume data exists)
            yaxis2=dict(
                overlaying='y',
                side='right',
                showgrid=False,
                showticklabels=False,
                range=[0, data['Close'].max() * 0.5] if 'Volume' in data.columns else None
            ),
            
            # Professional legend styling
            legend=dict(
                bgcolor='rgba(15, 20, 25, 0.95)',
                bordercolor=colors['border'],
                borderwidth=1,
                font=dict(size=13, color=colors['text_primary']),
                orientation='h',
                x=0.5,
                y=-0.12,
                xanchor='center',
                yanchor='top',
                itemsizing='constant',
                itemwidth=30
            ),
            
            # Enhanced interactivity
            dragmode='pan',
            hovermode='x unified',
            
            # Professional margins
            margin=dict(l=80, r=80, t=100, b=120),
            
            # Remove default annotations and add professional watermark
            annotations=[
                dict(
                    text="Professional Trading Analysis",
                    showarrow=False,
                    xref="paper", yref="paper",
                    x=0.99, y=0.01,
                    xanchor="right", yanchor="bottom",
                    font=dict(size=10, color=colors['text_secondary'], style='italic'),
                    opacity=0.6
                )
            ],
            
            # Professional styling enhancements
            separators=".,",
            showlegend=True
        )
        
        # Enhanced hover styling with professional appearance
        fig.update_traces(
            hoverlabel=dict(
                bgcolor='rgba(15, 20, 25, 0.95)',
                bordercolor=colors['accent'],
                font_size=13,
                font_family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
                font_color=colors['text_primary'],
                align='left'
            )
        )
        
        return fig.to_html(include_plotlyjs=True, div_id="chart")
    
    def analyze_stock(self, symbol, days=90):
        """Analyze a single stock"""
        data = self.fetch_stock_data(symbol, days)
        
        if data is None or data.empty:
            return {'symbol': symbol, 'error': f'No data available for {symbol}'}
        
        # Calculate SMAs - Changed to SMA 2 and SMA 12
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

# Global variable to track user-scanned stocks
user_scanned_stocks = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    global user_scanned_stocks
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
        
        # Update the global list of user-scanned stocks
        user_scanned_stocks = symbols
        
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

@app.route('/stock_table')
def stock_table():
    """Route to display comprehensive stock data table"""
    global user_scanned_stocks
    try:
        # Use user-scanned stocks if available, otherwise fall back to popular stocks
        if user_scanned_stocks:
            stocks_to_analyze = user_scanned_stocks
        else:
            # Fallback to popular stocks if no user analysis has been done yet
            stocks_to_analyze = [
                "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM", "JNJ", "V",
                "PG", "UNH", "HD", "MA", "DIS", "BAC", "XOM", "VZ", "KO", "PFE"
            ]
        
        stock_data = []
        for symbol in stocks_to_analyze:
            data = analyzer.get_stock_comprehensive_data(symbol)
            if data:
                stock_data.append(data)
        
        return jsonify(stock_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)