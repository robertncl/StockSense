import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

def format_currency(value: float) -> str:
    """Format a number as currency."""
    if pd.isna(value) or value is None:
        return "N/A"
    
    if abs(value) >= 1e12:
        return f"${value/1e12:.2f}T"
    elif abs(value) >= 1e9:
        return f"${value/1e9:.2f}B"
    elif abs(value) >= 1e6:
        return f"${value/1e6:.2f}M"
    elif abs(value) >= 1e3:
        return f"${value/1e3:.2f}K"
    else:
        return f"${value:.2f}"

def format_percentage(value: float) -> str:
    """Format a number as percentage."""
    if pd.isna(value) or value is None:
        return "N/A"
    return f"{value:.2f}%"

def get_stock_info(ticker) -> Optional[Dict[str, Any]]:
    """Get comprehensive stock information."""
    try:
        info = ticker.info
        hist = ticker.history(period="2d")
        
        if hist.empty or not info:
            return None
        
        current_price = hist['Close'].iloc[-1]
        previous_price = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        change = current_price - previous_price
        change_percent = (change / previous_price) * 100
        
        return {
            'name': info.get('longName', info.get('shortName', 'N/A')),
            'price': current_price,
            'change': change,
            'change_percent': change_percent,
            'market_cap': info.get('marketCap', 0),
            'volume': info.get('volume', 0),
            '52_week_high': info.get('fiftyTwoWeekHigh', 0),
            '52_week_low': info.get('fiftyTwoWeekLow', 0),
            'pe_ratio': info.get('trailingPE', 'N/A'),
            'beta': info.get('beta', 'N/A'),
            'dividend_yield': info.get('dividendYield', 'N/A'),
            'eps': info.get('trailingEps', 'N/A')
        }
    except Exception as e:
        print(f"Error getting stock info: {e}")
        return None

def calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate technical indicators for the stock data."""
    # Moving Averages
    df['MA20'] = df['Close'].rolling(window=20).mean()
    df['MA50'] = df['Close'].rolling(window=50).mean()
    df['MA200'] = df['Close'].rolling(window=200).mean()
    
    # Bollinger Bands
    df['BB_Middle'] = df['Close'].rolling(window=20).mean()
    bb_std = df['Close'].rolling(window=20).std()
    df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
    df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
    
    # RSI (Relative Strength Index)
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # MACD
    exp1 = df['Close'].ewm(span=12).mean()
    exp2 = df['Close'].ewm(span=26).mean()
    df['MACD'] = exp1 - exp2
    df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
    df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
    
    # Volume Moving Average
    df['Volume_MA'] = df['Volume'].rolling(window=20).mean()
    
    # Price Rate of Change
    df['ROC'] = ((df['Close'] - df['Close'].shift(12)) / df['Close'].shift(12)) * 100
    
    # Average True Range (ATR)
    high_low = df['High'] - df['Low']
    high_close = np.abs(df['High'] - df['Close'].shift())
    low_close = np.abs(df['Low'] - df['Close'].shift())
    true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    df['ATR'] = true_range.rolling(window=14).mean()
    
    return df

def calculate_performance_metrics(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate performance metrics for the stock."""
    if df.empty:
        return {}
    
    returns = df['Close'].pct_change().dropna()
    
    metrics = {
        'total_return': ((df['Close'].iloc[-1] / df['Close'].iloc[0]) - 1) * 100,
        'volatility': returns.std() * np.sqrt(252) * 100,  # Annualized volatility
        'sharpe_ratio': (returns.mean() * 252) / (returns.std() * np.sqrt(252)) if returns.std() > 0 else 0,
        'max_drawdown': calculate_max_drawdown(df['Close'].squeeze()),
        'avg_daily_return': returns.mean() * 100,
        'winning_days': (returns > 0).sum() / len(returns) * 100
    }
    
    return metrics

def calculate_max_drawdown(prices: pd.Series) -> float:
    """Calculate maximum drawdown."""
    cumulative = (1 + prices.pct_change()).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max
    return drawdown.min() * 100

def format_large_number(num: float) -> str:
    """Format large numbers with appropriate suffixes."""
    if pd.isna(num) or num is None:
        return "N/A"
    
    if abs(num) >= 1e12:
        return f"{num/1e12:.1f}T"
    elif abs(num) >= 1e9:
        return f"{num/1e9:.1f}B"
    elif abs(num) >= 1e6:
        return f"{num/1e6:.1f}M"
    elif abs(num) >= 1e3:
        return f"{num/1e3:.1f}K"
    else:
        return f"{num:.0f}"

def validate_stock_symbol(symbol: str) -> bool:
    """Validate if a stock symbol exists."""
    try:
        import yfinance as yf
        ticker = yf.Ticker(symbol)
        info = ticker.info
        return 'regularMarketPrice' in info or 'currentPrice' in info
    except:
        return False
