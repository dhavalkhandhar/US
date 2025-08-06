# tv_data.py
# This script is responsible for fetching historical OHLCV data from Yahoo Finance.

import yfinance as yf
import pandas as pd

def fetch_5min_ohlc(symbol, period="5d", interval="5m"):
    """
    Fetches 5-minute OHLC data for a given stock symbol using yfinance.

    Args:
        symbol (str): The stock ticker symbol.
        period (str): The period of data to fetch (e.g., "5d", "1mo").
        interval (str): The interval of data (e.g., "1m", "5m").

    Returns:
        pd.DataFrame or None: A pandas DataFrame with OHLCV data, or None on failure.
    """
    try:
        stock = yf.Ticker(symbol)
        df = stock.history(period=period, interval=interval)

        if df.empty:
            print(f"Warning: No data returned for {symbol}. It might be a delisted or invalid ticker.")
            return None

        df.rename(columns={
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
            'Volume': 'volume'
        }, inplace=True)
        
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        if not all(col in df.columns for col in required_columns):
            print(f"Error: Missing one of the required columns for {symbol}")
            return None

        # Check for sufficient data for indicator calculation
        if len(df) < 100: # A reasonable minimum for most indicators
            print(f"Warning: Insufficient data for {symbol}. Needed at least 100 candles.")
            return None

        return df

    except Exception as e:
        print(f"Error fetching data for {symbol} using yfinance: {e}")
        return None
