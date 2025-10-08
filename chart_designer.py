import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import yfinance as yf
from datetime import datetime, timedelta

class ChartDesigner:
    def __init__(self):
        self.themes = {
            'modern_dark': self.modern_dark_theme,
            'professional': self.professional_theme,
            'neon': self.neon_theme,
            'minimal': self.minimal_theme,
            'financial': self.financial_theme
        }
    
    def get_sample_data(self, symbol='AAPL', period='3mo'):
        """Get sample stock data for testing"""
        try:
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            
            # Calculate SMAs
    data['SMA_2'] = data['Close'].rolling(window=2).mean()
    data['SMA_12'] = data['Close'].rolling(window=12).mean()
    
    # Detect crossovers
            signals = self.detect_crossovers(data)
            
            return data, signals
        except Exception as e:
            print(f"Error fetching data: {e}")
            return None, None
    
    def detect_crossovers(self, data):
        """Detect SMA 2 and SMA 12 crossovers"""
        signals = []
        
        for i in range(1, len(data)):
            if pd.isna(data['SMA_2'].iloc[i]) or pd.isna(data['SMA_12'].iloc[i]):
                continue
                
            prev_sma2 = data['SMA_2'].iloc[i-1]
            curr_sma2 = data['SMA_2'].iloc[i]
            prev_sma12 = data['SMA_12'].iloc[i-1]
            curr_sma12 = data['SMA_12'].iloc[i]
            
            # Buy signal: SMA 2 crosses above SMA 12
            if prev_sma2 <= prev_sma12 and curr_sma2 > curr_sma12:
                signals.append({
                    'type': 'buy',
                    'date': data.index[i],
                    'price': data['Close'].iloc[i],
                    'sma2': curr_sma2,
                    'sma12': curr_sma12
                })
            
            # Sell signal: SMA 2 crosses below SMA 12
            elif prev_sma2 >= prev_sma12 and curr_sma2 < curr_sma12:
                signals.append({
                    'type': 'sell',
                    'date': data.index[i],
                    'price': data['Close'].iloc[i],
                    'sma2': curr_sma2,
                    'sma12': curr_sma12
                })
        
        return signals
    
    def modern_dark_theme(self, fig, symbol):
        """Modern dark theme with gradient background"""
        fig.update_layout(
            title=dict(
                text=f'🚀 {symbol} - Advanced Technical Analysis',
                font=dict(size=24, color='#FFFFFF', family='Roboto'),
                x=0.5,
                xanchor='center'
            ),
            plot_bgcolor='#0D1117',  # GitHub dark
            paper_bgcolor='#161B22',
            font=dict(color='#F0F6FC', family='Roboto'),
            height=800,
            xaxis=dict(
                title=dict(text='📅 Timeline', font=dict(size=16, color='#58A6FF')),
                gridcolor='rgba(88, 166, 255, 0.1)',
                showgrid=True,
                zeroline=False,
                linecolor='#30363D'
            ),
            yaxis=dict(
                title=dict(text='💵 Price (USD)', font=dict(size=16, color='#58A6FF')),
                gridcolor='rgba(88, 166, 255, 0.1)',
                showgrid=True,
                zeroline=False,
                linecolor='#30363D'
            ),
            legend=dict(
                bgcolor='rgba(13, 17, 23, 0.9)',
                bordercolor='#30363D',
                borderwidth=1,
                font=dict(size=14, color='#F0F6FC'),
                x=1.02,
                y=1
            )
        )
        return fig
    
    def professional_theme(self, fig, symbol):
        """Professional Bloomberg-style theme"""
        fig.update_layout(
            title=dict(
                text=f'{symbol} | Professional Trading Dashboard',
                font=dict(size=20, color='#FFFFFF', family='Arial Black'),
                x=0.5,
                xanchor='center'
            ),
            plot_bgcolor='#1E1E1E',
            paper_bgcolor='#2D2D2D',
            font=dict(color='#FFFFFF', family='Arial'),
            height=750,
            xaxis=dict(
                title=dict(text='Date', font=dict(size=14, color='#FFD700')),
                gridcolor='rgba(255, 255, 255, 0.1)',
                showgrid=True,
                zeroline=False,
                linecolor='#404040'
            ),
            yaxis=dict(
                title=dict(text='Price ($)', font=dict(size=14, color='#FFD700')),
                gridcolor='rgba(255, 255, 255, 0.1)',
                showgrid=True,
                zeroline=False,
                linecolor='#404040'
            ),
            legend=dict(
                bgcolor='rgba(30, 30, 30, 0.95)',
                bordercolor='#FFD700',
                borderwidth=2,
                font=dict(size=12, color='#FFFFFF'),
                x=1.02,
                y=1
            )
        )
        return fig
    
    def neon_theme(self, fig, symbol):
        """Cyberpunk neon theme"""
        fig.update_layout(
            title=dict(
                text=f'⚡ {symbol} CYBER TRADING ⚡',
                font=dict(size=22, color='#00FFFF', family='Courier New'),
                x=0.5,
                xanchor='center'
            ),
            plot_bgcolor='#0A0A0A',
            paper_bgcolor='#1A0A1A',
            font=dict(color='#00FFFF', family='Courier New'),
            height=800,
            xaxis=dict(
                title=dict(text='⏰ TIME AXIS', font=dict(size=14, color='#FF00FF')),
                gridcolor='rgba(0, 255, 255, 0.2)',
                showgrid=True,
                zeroline=False,
                linecolor='#FF00FF'
            ),
            yaxis=dict(
                title=dict(text='💰 VALUE AXIS', font=dict(size=14, color='#FF00FF')),
                gridcolor='rgba(0, 255, 255, 0.2)',
                showgrid=True,
                zeroline=False,
                linecolor='#FF00FF'
            ),
            legend=dict(
                bgcolor='rgba(10, 10, 10, 0.9)',
                bordercolor='#00FFFF',
                borderwidth=2,
                font=dict(size=12, color='#00FFFF'),
                x=1.02,
                y=1
            )
        )
        return fig
    
    def minimal_theme(self, fig, symbol):
        """Clean minimal theme"""
        fig.update_layout(
            title=dict(
                text=f'{symbol} Analysis',
                font=dict(size=18, color='#2C3E50', family='Helvetica'),
                x=0.5,
                xanchor='center'
            ),
            plot_bgcolor='#FFFFFF',
            paper_bgcolor='#F8F9FA',
            font=dict(color='#2C3E50', family='Helvetica'),
            height=700,
            xaxis=dict(
                title=dict(text='Date', font=dict(size=12, color='#34495E')),
                gridcolor='rgba(52, 73, 94, 0.1)',
                showgrid=True,
                zeroline=False,
                linecolor='#BDC3C7'
            ),
            yaxis=dict(
                title=dict(text='Price ($)', font=dict(size=12, color='#34495E')),
                gridcolor='rgba(52, 73, 94, 0.1)',
                showgrid=True,
                zeroline=False,
                linecolor='#BDC3C7'
            ),
            legend=dict(
                bgcolor='rgba(248, 249, 250, 0.9)',
                bordercolor='#BDC3C7',
                borderwidth=1,
                font=dict(size=11, color='#2C3E50'),
                x=1.02,
                y=1
            )
        )
        return fig
    
    def financial_theme(self, fig, symbol):
        """Traditional financial theme"""
        fig.update_layout(
            title=dict(
                text=f'{symbol} Financial Analysis',
                font=dict(size=20, color='#1F4E79', family='Times New Roman'),
                x=0.5,
                xanchor='center'
            ),
            plot_bgcolor='#FAFAFA',
            paper_bgcolor='#FFFFFF',
            font=dict(color='#1F4E79', family='Times New Roman'),
            height=750,
            xaxis=dict(
                title=dict(text='Trading Date', font=dict(size=14, color='#1F4E79')),
                gridcolor='rgba(31, 78, 121, 0.2)',
                showgrid=True,
                zeroline=False,
                linecolor='#D1D5DB'
            ),
            yaxis=dict(
                title=dict(text='Stock Price (USD)', font=dict(size=14, color='#1F4E79')),
                gridcolor='rgba(31, 78, 121, 0.2)',
                showgrid=True,
                zeroline=False,
                linecolor='#D1D5DB'
            ),
            legend=dict(
                bgcolor='rgba(255, 255, 255, 0.95)',
                bordercolor='#1F4E79',
                borderwidth=1,
                font=dict(size=12, color='#1F4E79'),
                x=1.02,
                y=1
            )
        )
        return fig
    
    def create_chart(self, data, signals, symbol, theme='modern_dark'):
        """Create chart with specified theme"""
        fig = go.Figure()
        
        # Theme-specific colors
        color_schemes = {
            'modern_dark': {
                'stock': '#58A6FF',
                'sma2': '#FFFFFF', 
                'sma12': '#FFA657',
                'buy': '#39D353',
                'sell': '#F85149'
            },
            'professional': {
                'stock': '#FFD700',
                'sma2': '#FFFFFF',
                'sma12': '#00BFFF',
                'buy': '#00FF7F',
                'sell': '#FF4500'
            },
            'neon': {
                'stock': '#00FFFF',
                'sma2': '#FFFFFF',
                'sma12': '#FF00FF',
                'buy': '#00FF00',
                'sell': '#FF0040'
            },
            'minimal': {
                'stock': '#3498DB',
                'sma2': '#2C3E50',
                'sma12': '#E74C3C',
                'buy': '#27AE60',
                'sell': '#E74C3C'
            },
            'financial': {
                'stock': '#1F4E79',
                'sma2': '#2E8B57',
                'sma12': '#B22222',
                'buy': '#228B22',
                'sell': '#DC143C'
            }
        }
        
        colors = color_schemes.get(theme, color_schemes['modern_dark'])
        
        # Add stock price line
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data['Close'],
            mode='lines',
            name='Stock Price',
            line=dict(color=colors['stock'], width=3),
            hovertemplate='<b>Stock Price</b><br>Date: %{x}<br>Price: $%{y:.2f}<extra></extra>'
        ))
        
        # Add SMA lines
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data['SMA_2'],
            mode='lines',
            name='SMA 2',
            line=dict(color=colors['sma2'], width=2.5, dash='solid'),
            hovertemplate='<b>SMA 2</b><br>Date: %{x}<br>Value: $%{y:.2f}<extra></extra>'
        ))
        
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data['SMA_12'],
            mode='lines',
            name='SMA 12',
            line=dict(color=colors['sma12'], width=2.5, dash='solid'),
            hovertemplate='<b>SMA 12</b><br>Date: %{x}<br>Value: $%{y:.2f}<extra></extra>'
        ))
        
        # Add buy/sell signals
        if signals:
            buy_dates = [s['date'] for s in signals if s['signal'] == 'BUY']
            buy_prices = [s['price'] for s in signals if s['signal'] == 'BUY']
            sell_dates = [s['date'] for s in signals if s['signal'] == 'SELL']
            sell_prices = [s['price'] for s in signals if s['signal'] == 'SELL']
            
            if buy_dates:
                fig.add_trace(go.Scatter(
                    x=buy_dates,
                    y=buy_prices,
                    mode='markers+text',
                    name='Buy Signals',
                    marker=dict(
                        symbol='triangle-up',
                        size=18,
                        color=colors['buy'],
                        line=dict(width=3, color='white')
                    ),
                    text=['B'] * len(buy_dates),
                    textposition='middle center',
                    textfont=dict(size=14, color='white', family='Arial Black'),
                    hovertemplate='<b>🟢 BUY SIGNAL</b><br>Date: %{x}<br>Price: $%{y:.2f}<extra></extra>'
                ))
            
            if sell_dates:
                fig.add_trace(go.Scatter(
                    x=sell_dates,
                    y=sell_prices,
                    mode='markers+text',
                    name='Sell Signals',
                    marker=dict(
                        symbol='triangle-down',
                        size=18,
                        color=colors['sell'],
                        line=dict(width=3, color='white')
                    ),
                    text=['S'] * len(sell_dates),
                    textposition='middle center',
                    textfont=dict(size=14, color='white', family='Arial Black'),
                    hovertemplate='<b>🔴 SELL SIGNAL</b><br>Date: %{x}<br>Price: $%{y:.2f}<extra></extra>'
                ))
        
        # Apply theme
        fig = self.themes[theme](fig, symbol)
        
        # Common settings
        fig.update_layout(
            dragmode='zoom',
            hovermode='x unified',
            showlegend=True,
            margin=dict(l=60, r=150, t=80, b=60)
        )
        
        return fig
    
    def test_all_themes(self, symbol='AAPL'):
        """Test all themes and save as HTML files"""
        data, signals = self.get_sample_data(symbol)
        
        if data is None:
            print("Failed to get data")
            return
        
        for theme_name in self.themes.keys():
            print(f"Creating {theme_name} theme...")
            fig = self.create_chart(data, signals, symbol, theme_name)
            filename = f"chart_{theme_name}_{symbol}.html"
            fig.write_html(filename)
            print(f"Saved: {filename}")
        
        print(f"\nCreated {len(self.themes)} different chart themes!")
        print("Open the HTML files in your browser to compare designs.")

if __name__ == "__main__":
    designer = ChartDesigner()
    
    # Test with different symbols
    symbols = ['AAPL', 'GOOGL', 'MSFT']
    
    print("🎨 Chart Designer - Testing Multiple Themes")
    print("=" * 50)
    
    for symbol in symbols:
        print(f"\n📊 Testing themes for {symbol}...")
        designer.test_all_themes(symbol)
    
    print("\n✅ All themes generated successfully!")
    print("Check the generated HTML files to see different design options.")