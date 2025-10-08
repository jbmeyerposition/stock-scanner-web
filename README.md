# Stock Scanner Web Application

A comprehensive web-based stock scanner that detects SMA (Simple Moving Average) crossovers for real-time market analysis with Python backend integration.

## 🚀 Features

### Core Functionality
- **Real-time Stock Analysis**: Analyze multiple stocks simultaneously using live market data
- **SMA Crossover Detection**: Detects when SMA 2 crosses above or below SMA 12
- **Interactive Charts**: Plotly-powered candlestick charts with SMA lines and crossover signals
- **Market Data Integration**: Uses yfinance for real-time stock data from Yahoo Finance

### Advanced Features
- **Excel/CSV File Upload**: Upload files containing stock symbols for batch analysis
- **Market Scanning**: Quick analysis of Nasdaq 100 and NYSE 100 stocks
- **Advanced Filtering**: Filter results by signal type (Buy/Sell) and sector
- **Sector Classification**: Automatic sector assignment for better organization
- **Error Handling**: Comprehensive error handling for API limits and network issues
- **Dark Theme**: Modern dark interface optimized for extended use
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## 🆕 Enhanced Python Integration

### Real Market Data
- **Live Stock Prices**: Fetches real-time data from Yahoo Finance API
- **Historical Analysis**: Configurable historical data periods (30-365 days)
- **Market Coverage**: Support for Nasdaq and NYSE markets
- **Rate Limit Handling**: Built-in protection against API rate limits

### Backend Processing
- **Flask API**: RESTful endpoints for stock analysis
- **Excel Processing**: Server-side Excel/CSV file processing with openpyxl
- **Market Symbol Loading**: Pre-configured lists of popular market symbols
- **Concurrent Processing**: Efficient handling of multiple stock analyses

## 📊 How to Use

### Manual Stock Analysis
1. Enter stock symbols separated by commas (e.g., AAPL, MSFT, GOOGL)
2. Set the historical data period (30-365 days)
3. Click "Analyze Stocks" to start the analysis

### Excel/CSV File Upload
1. Click "Choose File" and select an Excel/CSV file with stock symbols
2. The system will automatically extract symbols from the first column
3. Symbols will be loaded into the input field
4. Click "Analyze Stocks" to process all symbols

### Market Scanning
1. Click "Nasdaq 100" or "NYSE 100" for pre-loaded market symbols
2. The system will automatically load and analyze popular stocks
3. Results will display with sector information and filtering options

### Filtering Results
- **Signal Filter**: Show only Buy signals, Sell signals, or All signals
- **Sector Filter**: Filter by Technology, Healthcare, Finance, Consumer, Energy, Industrial
- Filters apply in real-time without re-analyzing data

## 📁 Excel File Format

Your Excel/CSV file should have stock symbols in the first column:

```
Symbol
AAPL
MSFT
GOOGL
TSLA
AMZN
NVDA
META
```

Or without headers:
```
AAPL
MSFT
GOOGL
TSLA
AMZN
```

## 🔧 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Internet connection for real-time data

### Step-by-Step Installation

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd stock_scanner_web
   ```

2. **Install Python Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**
   ```bash
   python app.py
   ```

4. **Access the Application**
   Open your browser to `http://localhost:5000`

### Dependencies
```
Flask==2.3.3
yfinance==0.2.18
pandas==2.0.3
plotly==5.15.0
matplotlib==3.7.2
requests==2.31.0
openpyxl==3.1.2
Werkzeug==2.3.7
```

## 🏗️ Project Structure

```
stock_scanner_web/
├── app.py                 # Main Flask application with StockAnalyzer class
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
├── templates/
│   └── index.html        # Main web interface with dark theme
└── static/               # Static assets (if any)
```

## 🔍 Technical Details

### SMA Crossover Strategy
- **SMA 2**: 2-period Simple Moving Average (short-term trend indicator)
- **SMA 12**: 12-period Simple Moving Average (medium-term trend indicator)
- **Buy Signal**: Generated when SMA 2 crosses above SMA 12 (bullish crossover)
- **Sell Signal**: Generated when SMA 2 crosses below SMA 12 (bearish crossover)

### API Endpoints
- `POST /analyze`: Analyze stocks with symbols and parameters
- `POST /upload_excel`: Process uploaded Excel/CSV files
- `GET /market_symbols/<market>`: Get pre-configured market symbols

### Error Handling
- Network timeout protection
- API rate limit management
- Invalid symbol detection
- File format validation
- Graceful error reporting to users

## 🎯 Market Coverage

### Supported Markets
- **Nasdaq 100**: Top 100 technology and growth companies
- **NYSE 100**: Major companies listed on New York Stock Exchange
- **Custom Lists**: Upload your own symbol lists via Excel/CSV

### Sector Classification
- Technology (AAPL, MSFT, GOOGL, etc.)
- Healthcare (JNJ, PFE, ABT, etc.)
- Finance (JPM, BAC, V, etc.)
- Consumer (WMT, PG, KO, etc.)
- Energy (XOM, CVX, COP, etc.)
- Industrial and Others

## ⚠️ Important Notes

### Disclaimer
This application is for educational and informational purposes only. It should not be considered as financial advice. Always conduct your own research and consult with financial professionals before making investment decisions.

### Data Sources
- Stock data provided by Yahoo Finance via yfinance library
- Real-time data may have delays as per Yahoo Finance terms
- Historical data accuracy depends on the data provider

### Performance Considerations
- Large symbol lists may take longer to process
- API rate limits may affect processing speed
- Consider analyzing stocks in smaller batches for optimal performance

## 🐛 Troubleshooting

### Common Issues
1. **Python not found**: Ensure Python 3.8+ is installed and in PATH
2. **Module not found**: Run `pip install -r requirements.txt`
3. **Network errors**: Check internet connection and firewall settings
4. **Slow performance**: Reduce the number of symbols or historical days

### Support
For issues or questions, please check the error messages in the web interface, which provide detailed information about any problems encountered during analysis.

## License

MIT License