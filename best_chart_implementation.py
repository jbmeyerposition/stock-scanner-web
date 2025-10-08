import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import yfinance as yf
import json
import plotly.utils

class OptimizedChartCreator:
    """
    Optimized chart creator with the best design elements
    from multiple theme testing for stock analysis
    """
    
    def __init__(self):
        self.color_palette = {
            'background': '#0F1419',      # Deep space blue
            'paper': '#1A1F2E',          # Darker blue-gray
            'grid': 'rgba(99, 179, 237, 0.1)',  # Subtle blue grid
            'text': '#E6EDF3',           # Light blue-white
            'accent': '#63B3ED',         # Bright blue accent
            'stock_price': '#FFD700',    # Gold for stock price
            'sma2': '#FFFFFF',          # Pure white for SMA 2
            'sma12': '#00D4FF',         # Cyan blue for SMA 12
            'buy_signal': '#00FF88',    # Bright green
            'sell_signal': '#FF4757',   # Bright red
            'border': '#2D3748'         # Border color
        }
    
    def create_optimized_chart(self, symbol, data, sma2, sma12, signals):
        """
        Create the most optimized chart design for stock analysis
        """
        fig = go.Figure()
        
        # 1. Stock Price Line - Most prominent
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data['Close'],
            mode='lines',
            name='📈 Stock Price',
            line=dict(
                color=self.color_palette['stock_price'], 
                width=4,
                shape='spline',  # Smooth curves
                smoothing=0.3
            ),
            hovertemplate='<b>Stock Price</b><br>' +
                         'Date: %{x|%Y-%m-%d}<br>' +
                         'Price: $%{y:,.2f}<br>' +
                         '<extra></extra>',
            showlegend=True
        ))
        
        # 2. SMA 2 Line - Clean and visible
        fig.add_trace(go.Scatter(
            x=data.index,
            y=sma2,
            mode='lines',
            name='⚪ SMA 2',
            line=dict(
                color=self.color_palette['sma2'], 
                width=3,
                dash='solid'
            ),
            hovertemplate='<b>SMA 2</b><br>' +
                         'Date: %{x|%Y-%m-%d}<br>' +
                         'Value: $%{y:,.2f}<br>' +
                         '<extra></extra>',
            showlegend=True
        ))
        
        # 3. SMA 12 Line - Distinct color
        fig.add_trace(go.Scatter(
            x=data.index,
            y=sma12,
            mode='lines',
            name='🔵 SMA 12',
            line=dict(
                color=self.color_palette['sma12'], 
                width=3,
                dash='solid'
            ),
            hovertemplate='<b>SMA 12</b><br>' +
                         'Date: %{x|%Y-%m-%d}<br>' +
                         'Value: $%{y:,.2f}<br>' +
                         '<extra></extra>',
            showlegend=True
        ))
        
        # 4. Buy/Sell Signals - Enhanced visibility
        if signals:
            buy_dates = [pd.to_datetime(s['date']) for s in signals if s['signal'] == 'BUY']
            buy_prices = [s['price'] for s in signals if s['signal'] == 'BUY']
            sell_dates = [pd.to_datetime(s['date']) for s in signals if s['signal'] == 'SELL']
            sell_prices = [s['price'] for s in signals if s['signal'] == 'SELL']
            
            # Buy signals
            if buy_dates:
                fig.add_trace(go.Scatter(
                    x=buy_dates,
                    y=buy_prices,
                    mode='markers+text',
                    name='🟢 Buy Signals',
                    marker=dict(
                        symbol='triangle-up',
                        size=20,
                        color=self.color_palette['buy_signal'],
                        line=dict(width=3, color='white'),
                        opacity=0.9
                    ),
                    text=['B'] * len(buy_dates),
                    textposition='middle center',
                    textfont=dict(
                        size=14,
                        color='black',
                        family='Arial Black'
                    ),
                    hovertemplate='<b>🚀 BUY SIGNAL</b><br>' +
                                 'Date: %{x|%Y-%m-%d}<br>' +
                                 'Price: $%{y:,.2f}<br>' +
                                 'Signal: SMA 2 crosses above SMA 12<br>' +
                                 '<extra></extra>',
                    showlegend=True
                ))
            
            # Sell signals
            if sell_dates:
                fig.add_trace(go.Scatter(
                    x=sell_dates,
                    y=sell_prices,
                    mode='markers+text',
                    name='🔴 Sell Signals',
                    marker=dict(
                        symbol='triangle-down',
                        size=20,
                        color=self.color_palette['sell_signal'],
                        line=dict(width=3, color='white'),
                        opacity=0.9
                    ),
                    text=['S'] * len(sell_dates),
                    textposition='middle center',
                    textfont=dict(
                        size=14,
                        color='white',
                        family='Arial Black'
                    ),
                    hovertemplate='<b>📉 SELL SIGNAL</b><br>' +
                                 'Date: %{x|%Y-%m-%d}<br>' +
                                 'Price: $%{y:,.2f}<br>' +
                                 'Signal: SMA 2 crosses below SMA 12<br>' +
                                 '<extra></extra>',
                    showlegend=True
                ))
        
        # 5. Optimized Layout Design
        fig.update_layout(
            # Title
            title=dict(
                text=f'🚀 {symbol} | Advanced Technical Analysis Dashboard',
                font=dict(
                    size=24, 
                    color=self.color_palette['text'], 
                    family='Segoe UI'
                ),
                x=0.5,
                xanchor='center',
                pad=dict(t=20)
            ),
            
            # Background colors
            plot_bgcolor=self.color_palette['background'],
            paper_bgcolor=self.color_palette['paper'],
            
            # Font
            font=dict(
                color=self.color_palette['text'], 
                family='Segoe UI',
                size=12
            ),
            
            # Dimensions
            height=800,
            width=1200,
            
            # X-axis
            xaxis=dict(
                title=dict(
                    text='📅 Trading Timeline',
                    font=dict(size=16, color=self.color_palette['accent'])
                ),
                gridcolor=self.color_palette['grid'],
                showgrid=True,
                zeroline=False,
                linecolor=self.color_palette['border'],
                tickformat='%Y-%m-%d',
                rangeslider=dict(visible=False),
                type='date'
            ),
            
            # Y-axis
            yaxis=dict(
                title=dict(
                    text='💰 Price (USD)',
                    font=dict(size=16, color=self.color_palette['accent'])
                ),
                gridcolor=self.color_palette['grid'],
                showgrid=True,
                zeroline=False,
                linecolor=self.color_palette['border'],
                tickformat='$,.2f',
                fixedrange=False
            ),
            
            # Legend
            legend=dict(
                bgcolor='rgba(26, 31, 46, 0.95)',
                bordercolor=self.color_palette['border'],
                borderwidth=2,
                font=dict(size=14, color=self.color_palette['text']),
                orientation='v',
                x=1.02,
                y=1,
                xanchor='left',
                yanchor='top'
            ),
            
            # Interaction
            dragmode='zoom',
            hovermode='x unified',
            
            # Margins
            margin=dict(l=80, r=180, t=100, b=80),
            
            # Annotations for better UX
            annotations=[
                dict(
                    text="💡 Tip: Use mouse wheel to zoom, drag to pan",
                    showarrow=False,
                    xref="paper", yref="paper",
                    x=0.02, y=0.98,
                    xanchor="left", yanchor="top",
                    font=dict(size=11, color=self.color_palette['accent']),
                    bgcolor="rgba(26, 31, 46, 0.8)",
                    bordercolor=self.color_palette['border'],
                    borderwidth=1
                )
            ]
        )
        
        # 6. Enhanced Hover and Spike Lines
        fig.update_layout(
            xaxis=dict(
                showspikes=True,
                spikecolor=self.color_palette['accent'],
                spikesnap="cursor",
                spikemode="across",
                spikethickness=2,
                spikedash="dot"
            ),
            yaxis=dict(
                showspikes=True,
                spikecolor=self.color_palette['accent'],
                spikesnap="cursor",
                spikemode="across",
                spikethickness=2,
                spikedash="dot"
            )
        )
        
        # 7. Enhanced Hover Labels
        fig.update_traces(
            hoverlabel=dict(
                bgcolor='rgba(26, 31, 46, 0.95)',
                bordercolor=self.color_palette['accent'],
                font_size=13,
                font_family="Segoe UI",
                font_color=self.color_palette['text']
            )
        )
        
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

# Example usage and testing
if __name__ == "__main__":
    # Test the optimized chart
    creator = OptimizedChartCreator()
    
    # Sample data for testing
    dates = pd.date_range('2024-01-01', periods=100, freq='D')
    np.random.seed(42)
    prices = 100 + np.cumsum(np.random.randn(100) * 0.5)
    
    data = pd.DataFrame({
        'Close': prices,
        'Open': prices * 0.99,
        'High': prices * 1.02,
        'Low': prices * 0.98
    }, index=dates)
    
    sma2 = data['Close'].rolling(2).mean()
    sma12 = data['Close'].rolling(12).mean()
    
    # Sample signals
    signals = [
        {'date': dates[20], 'price': prices[20], 'signal': 'BUY'},
        {'date': dates[50], 'price': prices[50], 'signal': 'SELL'},
        {'date': dates[80], 'price': prices[80], 'signal': 'BUY'}
    ]
    
    chart_json = creator.create_optimized_chart('TEST', data, sma2, sma12, signals)
    print("✅ Optimized chart created successfully!")
    print("This implementation provides the best visual design for stock analysis.")