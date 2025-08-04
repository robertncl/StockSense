import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import io
from utils import format_currency, format_percentage, get_stock_info, calculate_technical_indicators

# Page configuration
st.set_page_config(
    page_title="Stock Analysis Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Main title
st.markdown("<h1 class='main-title'>📈 Stock Analysis Dashboard</h1>", unsafe_allow_html=True)

# Sidebar for inputs
with st.sidebar:
    st.markdown("<h2 class='sidebar-title'>Stock Search</h2>", unsafe_allow_html=True)
    
    # Stock symbol input
    symbol = st.text_input(
        "Enter Stock Symbol",
        value="AAPL",
        help="Enter a valid stock symbol (e.g., AAPL, GOOGL, TSLA)"
    ).upper()
    
    # Time period selection
    period_options = {
        "1 Week": "7d",
        "1 Month": "1mo",
        "3 Months": "3mo",
        "6 Months": "6mo",
        "1 Year": "1y",
        "2 Years": "2y",
        "5 Years": "5y"
    }
    
    selected_period = st.selectbox(
        "Select Time Period",
        options=list(period_options.keys()),
        index=4  # Default to 1 Year
    )
    
    # Chart type selection
    chart_type = st.radio(
        "Chart Type",
        ["Candlestick", "Line Chart", "OHLC"]
    )
    
    # Technical indicators
    st.markdown("<h3 class='sidebar-subtitle'>Technical Indicators</h3>", unsafe_allow_html=True)
    show_ma = st.checkbox("Moving Averages", value=True)
    show_volume = st.checkbox("Volume", value=True)
    show_rsi = st.checkbox("RSI", value=False)
    show_bollinger = st.checkbox("Bollinger Bands", value=False)

# Main content area
if symbol:
    try:
        # Create ticker object
        ticker = yf.Ticker(symbol)
        
        # Get stock info
        info = get_stock_info(ticker)
        
        if info is None:
            st.error(f"❌ Invalid stock symbol: {symbol}. Please enter a valid stock symbol.")
        else:
            # Display stock information header
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class='metric-card'>
                    <h3>{info['name']}</h3>
                    <p class='symbol'>{symbol}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                price_color = "green" if info['change'] >= 0 else "red"
                st.markdown(f"""
                <div class='metric-card'>
                    <h3 class='{price_color}'>{format_currency(info['price'])}</h3>
                    <p>{format_currency(info['change'])} ({format_percentage(info['change_percent'])})</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class='metric-card'>
                    <h3>Market Cap</h3>
                    <p>{format_currency(info['market_cap'])}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                <div class='metric-card'>
                    <h3>Volume</h3>
                    <p>{info['volume']:,}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Get historical data
            with st.spinner("Loading historical data..."):
                hist_data = ticker.history(period=period_options[selected_period])
                
                if hist_data.empty:
                    st.error("No historical data available for this symbol.")
                else:
                    # Calculate technical indicators
                    hist_data = calculate_technical_indicators(hist_data)
                    
                    # Create charts
                    st.markdown("<h2 class='section-title'>📊 Price Chart</h2>", unsafe_allow_html=True)
                    
                    # Main price chart
                    if chart_type == "Candlestick":
                        fig = go.Figure(data=[go.Candlestick(
                            x=hist_data.index,
                            open=hist_data['Open'],
                            high=hist_data['High'],
                            low=hist_data['Low'],
                            close=hist_data['Close'],
                            name="Price"
                        )])
                    elif chart_type == "Line Chart":
                        fig = go.Figure(data=[go.Scatter(
                            x=hist_data.index,
                            y=hist_data['Close'],
                            mode='lines',
                            name='Close Price',
                            line=dict(color='#00D4AA', width=2)
                        )])
                    else:  # OHLC
                        fig = go.Figure(data=[go.Ohlc(
                            x=hist_data.index,
                            open=hist_data['Open'],
                            high=hist_data['High'],
                            low=hist_data['Low'],
                            close=hist_data['Close'],
                            name="OHLC"
                        )])
                    
                    # Add moving averages if selected
                    if show_ma:
                        fig.add_trace(go.Scatter(
                            x=hist_data.index,
                            y=hist_data['MA20'],
                            mode='lines',
                            name='MA20',
                            line=dict(color='#4834DF', width=1)
                        ))
                        fig.add_trace(go.Scatter(
                            x=hist_data.index,
                            y=hist_data['MA50'],
                            mode='lines',
                            name='MA50',
                            line=dict(color='#FF4757', width=1)
                        ))
                    
                    # Add Bollinger Bands if selected
                    if show_bollinger:
                        fig.add_trace(go.Scatter(
                            x=hist_data.index,
                            y=hist_data['BB_Upper'],
                            mode='lines',
                            name='BB Upper',
                            line=dict(color='#FFA726', width=1, dash='dash')
                        ))
                        fig.add_trace(go.Scatter(
                            x=hist_data.index,
                            y=hist_data['BB_Lower'],
                            mode='lines',
                            name='BB Lower',
                            line=dict(color='#FFA726', width=1, dash='dash'),
                            fill='tonexty',
                            fillcolor='rgba(255, 167, 38, 0.1)'
                        ))
                    
                    # Update layout
                    fig.update_layout(
                        title=f"{symbol} - {selected_period}",
                        xaxis_title="Date",
                        yaxis_title="Price ($)",
                        template="plotly_dark",
                        height=500,
                        showlegend=True,
                        plot_bgcolor='#1A1A1A',
                        paper_bgcolor='#1A1A1A'
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Volume chart if selected
                    if show_volume:
                        st.markdown("<h3 class='section-subtitle'>📊 Volume</h3>", unsafe_allow_html=True)
                        volume_fig = go.Figure(data=[go.Bar(
                            x=hist_data.index,
                            y=hist_data['Volume'],
                            name='Volume',
                            marker_color='#00D4AA'
                        )])
                        
                        volume_fig.update_layout(
                            title="Trading Volume",
                            xaxis_title="Date",
                            yaxis_title="Volume",
                            template="plotly_dark",
                            height=300,
                            plot_bgcolor='#1A1A1A',
                            paper_bgcolor='#1A1A1A'
                        )
                        
                        st.plotly_chart(volume_fig, use_container_width=True)
                    
                    # RSI chart if selected
                    if show_rsi:
                        st.markdown("<h3 class='section-subtitle'>📈 RSI (Relative Strength Index)</h3>", unsafe_allow_html=True)
                        rsi_fig = go.Figure()
                        
                        rsi_fig.add_trace(go.Scatter(
                            x=hist_data.index,
                            y=hist_data['RSI'],
                            mode='lines',
                            name='RSI',
                            line=dict(color='#4834DF', width=2)
                        ))
                        
                        # Add RSI reference lines
                        rsi_fig.add_hline(y=70, line_dash="dash", line_color="#FF4757", annotation_text="Overbought (70)")
                        rsi_fig.add_hline(y=30, line_dash="dash", line_color="#00D4AA", annotation_text="Oversold (30)")
                        
                        rsi_fig.update_layout(
                            title="RSI Indicator",
                            xaxis_title="Date",
                            yaxis_title="RSI",
                            template="plotly_dark",
                            height=300,
                            yaxis=dict(range=[0, 100]),
                            plot_bgcolor='#1A1A1A',
                            paper_bgcolor='#1A1A1A'
                        )
                        
                        st.plotly_chart(rsi_fig, use_container_width=True)
                    
                    # Data table
                    st.markdown("<h2 class='section-title'>📋 Historical Data</h2>", unsafe_allow_html=True)
                    
                    # Prepare data for display
                    display_data = hist_data[['Open', 'High', 'Low', 'Close', 'Volume']].copy()
                    display_data = display_data.round(2)
                    display_data.index = pd.to_datetime(display_data.index).strftime('%Y-%m-%d')
                    
                    # Display the data table
                    st.dataframe(
                        display_data,
                        use_container_width=True,
                        height=400
                    )
                    
                    # Key statistics
                    st.markdown("<h2 class='section-title'>📊 Key Statistics</h2>", unsafe_allow_html=True)
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric(
                            "52 Week High",
                            format_currency(info.get('52_week_high', 0)),
                            delta=None
                        )
                    
                    with col2:
                        st.metric(
                            "52 Week Low",
                            format_currency(info.get('52_week_low', 0)),
                            delta=None
                        )
                    
                    with col3:
                        st.metric(
                            "P/E Ratio",
                            f"{info.get('pe_ratio', 'N/A')}",
                            delta=None
                        )
                    
                    with col4:
                        st.metric(
                            "Beta",
                            f"{info.get('beta', 'N/A')}",
                            delta=None
                        )
                    
                    # Export functionality
                    st.markdown("<h2 class='section-title'>💾 Export Data</h2>", unsafe_allow_html=True)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # CSV export
                        csv_buffer = io.StringIO()
                        display_data.to_csv(csv_buffer)
                        csv_data = csv_buffer.getvalue()
                        
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv_data,
                            file_name=f"{symbol}_{selected_period}_data.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    
                    with col2:
                        # JSON export
                        json_data = display_data.to_json(orient='index', indent=2)
                        
                        st.download_button(
                            label="📥 Download JSON",
                            data=json_data.encode('utf-8'),
                            file_name=f"{symbol}_{selected_period}_data.json",
                            mime="application/json",
                            use_container_width=True
                        )

    except Exception as e:
        st.error(f"❌ Error retrieving data for {symbol}: {str(e)}")
        st.info("Please check the stock symbol and try again. Make sure you have an internet connection.")

else:
    st.info("👆 Please enter a stock symbol in the sidebar to get started.")

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #888;'>Data provided by Yahoo Finance • Built with Streamlit</p>",
    unsafe_allow_html=True
)
