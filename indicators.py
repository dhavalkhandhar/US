# indicators.py

import pandas as pd
import numpy as np

def ema_crossover(df, short_window=5, long_window=10):
    """
    Detects a bullish or bearish EMA crossover.
    Using shorter periods for scalping.
    """
    if len(df) < long_window + 1:
        return "Neutral"
    
    df['EMA_Short'] = df['close'].ewm(span=short_window, adjust=False).mean()
    df['EMA_Long'] = df['close'].ewm(span=long_window, adjust=False).mean()
    
    crossover_bullish = (df['EMA_Short'].iloc[-1] > df['EMA_Long'].iloc[-1]) and (df['EMA_Short'].iloc[-2] <= df['EMA_Long'].iloc[-2])
    crossover_bearish = (df['EMA_Short'].iloc[-1] < df['EMA_Long'].iloc[-1]) and (df['EMA_Short'].iloc[-2] >= df['EMA_Long'].iloc[-2])
    
    if crossover_bullish:
        return "Bullish"
    elif crossover_bearish:
        return "Bearish"
    else:
        return "Neutral"

def rsi(df, period=14, oversold=30, overbought=70):
    """
    Calculates RSI and returns a signal.
    """
    if len(df) < period:
        return "Neutral"
        
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).ewm(alpha=1/period, adjust=False).mean()
    loss = (-delta.where(delta < 0, 0)).ewm(alpha=1/period, adjust=False).mean()

    if loss.iloc[-1] == 0:
        return "Neutral"

    rs = gain / loss
    rsi_val = 100 - (100 / (1 + rs))

    if rsi_val.iloc[-1] < oversold:
        return "Oversold"
    elif rsi_val.iloc[-1] > overbought:
        return "Overbought"
    else:
        return "Neutral"

def macd(df, fast_period=12, slow_period=26, signal_period=9):
    """
    Calculates MACD and its signal line, returning a signal.
    """
    if len(df) < slow_period + signal_period:
        return "Neutral"
        
    df['EMA_Fast'] = df['close'].ewm(span=fast_period, adjust=False).mean()
    df['EMA_Slow'] = df['close'].ewm(span=slow_period, adjust=False).mean()
    df['MACD'] = df['EMA_Fast'] - df['EMA_Slow']
    df['Signal_Line'] = df['MACD'].ewm(span=signal_period, adjust=False).mean()

    if df['MACD'].iloc[-1] > df['Signal_Line'].iloc[-1] and df['MACD'].iloc[-2] <= df['Signal_Line'].iloc[-2]:
        return "Bullish"
    elif df['MACD'].iloc[-1] < df['Signal_Line'].iloc[-1] and df['MACD'].iloc[-2] >= df['Signal_Line'].iloc[-2]:
        return "Bearish"
    else:
        return "Neutral"

def supertrend(df, period=10, factor=3):
    """
    Calculates Supertrend and its signal, and returns upper/lower bands.
    """
    if len(df) < period:
        return "Neutral", 0, 0
    
    hl2 = (df['high'] + df['low']) / 2
    atr = pd.Series(df['high'] - df['low']).rolling(period).mean()

    upper_band = hl2 + (factor * atr)
    lower_band = hl2 - (factor * atr)

    supertrend_col = [True] * len(df)  # True for Buy, False for Sell
    for curr in range(period, len(df)):
        prev = curr - 1
        if df['close'].iloc[curr] > upper_band.iloc[prev]:
            supertrend_col[curr] = True
        elif df['close'].iloc[curr] < lower_band.iloc[prev]:
            supertrend_col[curr] = False
        else:
            supertrend_col[curr] = supertrend_col[prev]
            if supertrend_col[curr] and lower_band.iloc[curr] < lower_band.iloc[prev]:
                lower_band.iloc[curr] = lower_band.iloc[prev]
            elif not supertrend_col[curr] and upper_band.iloc[curr] > upper_band.iloc[prev]:
                upper_band.iloc[curr] = upper_band.iloc[prev]

    trend = supertrend_col[-1]
    supertrend_signal = "Buy" if trend else "Sell"

    return supertrend_signal, lower_band.iloc[-1], upper_band.iloc[-1]

def bollinger_bands_squeeze(df, period=20, num_std=2):
    """
    Detects a Bollinger Band squeeze and breakout.
    """
    if len(df) < period:
        return "Neutral"
        
    df['MA'] = df['close'].rolling(window=period).mean()
    df['StdDev'] = df['close'].rolling(window=period).std()

    df['UpperBand'] = df['MA'] + (df['StdDev'] * num_std)
    df['LowerBand'] = df['MA'] - (df['StdDev'] * num_std)

    if (df['UpperBand'].iloc[-1] - df['LowerBand'].iloc[-1]) < (df['UpperBand'].iloc[-2] - df['LowerBand'].iloc[-2]):
        if df['close'].iloc[-1] > df['UpperBand'].iloc[-1]:
            return "Breakout_Bullish"
        elif df['close'].iloc[-1] < df['LowerBand'].iloc[-1]:
            return "Breakout_Bearish"
    return "Neutral"

def calculate_indicators(df):
    """Calculates and returns a dictionary of all indicator signals."""
    if len(df) < 60: # Ensure enough data for a 60-period Bollinger band squeeze
        return None
        
    indicators = {}
    indicators["RSI"] = rsi(df)
    indicators["MACD_Signal"] = macd(df)
    indicators["Supertrend"], _, _ = supertrend(df)
    indicators["Bollinger_Squeeze"] = bollinger_bands_squeeze(df)
    indicators["EMA_Crossover"] = ema_crossover(df)

    return indicators
