# patterns.py

def is_bullish_engulfing(candles):
    if len(candles) < 2:
        return False
    prev, curr = candles[-2], candles[-1]
    if (
        prev['close'] < prev['open'] and
        curr['close'] > curr['open'] and
        curr['open'] < prev['close'] and
        curr['close'] > prev['open']
    ):
        return "Bullish Engulfing"
    return False

def is_bearish_engulfing(candles):
    if len(candles) < 2:
        return False
    prev, curr = candles[-2], candles[-1]
    if (
        prev['close'] > prev['open'] and
        curr['close'] < curr['open'] and
        curr['open'] > prev['close'] and
        curr['close'] < prev['open']
    ):
        return "Bearish Engulfing"
    return False

def is_bullish_marubozu(candle):
    body = abs(candle['close'] - candle['open'])
    full = candle['high'] - candle['low']
    if candle['close'] > candle['open'] and (body / full) > 0.9:
        return "Bullish Marubozu"
    return False

def is_bearish_marubozu(candle):
    body = abs(candle['close'] - candle['open'])
    full = candle['high'] - candle['low']
    if candle['close'] < candle['open'] and (body / full) > 0.9:
        return "Bearish Marubozu"
    return False

def is_hammer(candle):
    body = abs(candle['close'] - candle['open'])
    lower_shadow = candle['open'] - candle['low'] if candle['close'] > candle['open'] else candle['close'] - candle['low']
    if lower_shadow > 2 * body and (candle['high'] - candle['open']) < body:
        return "Hammer"
    return False

def is_shooting_star(candle):
    body = abs(candle['close'] - candle['open'])
    upper_shadow = candle['high'] - candle['close'] if candle['close'] > candle['open'] else candle['high'] - candle['open']
    if upper_shadow > 2 * body and (candle['open'] - candle['low']) < body:
        return "Shooting Star"
    return False

def is_piercing_pattern(candles):
    if len(candles) < 2:
        return False
    prev, curr = candles[-2], candles[-1]
    midpoint = (prev['open'] + prev['close']) / 2
    if (
        prev['close'] < prev['open'] and
        curr['open'] < prev['low'] and
        curr['close'] > midpoint and
        curr['close'] < prev['open']
    ):
        return "Piercing Pattern"
    return False

def is_dark_cloud_cover(candles):
    if len(candles) < 2:
        return False
    prev, curr = candles[-2], candles[-1]
    midpoint = (prev['open'] + prev['close']) / 2
    if (
        prev['close'] > prev['open'] and
        curr['open'] > prev['high'] and
        curr['close'] < midpoint and
        curr['close'] > prev['open']
    ):
        return "Dark Cloud Cover"
    return False

def detect_candlestick_patterns(df):
    candles = df[-3:].to_dict('records')
    results = {}

    results["Bullish_Engulfing"] = is_bullish_engulfing(candles)
    results["Bearish_Engulfing"] = is_bearish_engulfing(candles)
    results["Marubozu_Bull"] = is_bullish_marubozu(candles[-1])
    results["Marubozu_Bear"] = is_bearish_marubozu(candles[-1])
    results["Hammer"] = is_hammer(candles[-1])
    results["Shooting_Star"] = is_shooting_star(candles[-1])
    results["Piercing_Pattern"] = is_piercing_pattern(candles)
    results["Dark_Cloud_Cover"] = is_dark_cloud_cover(candles)
    
    return results
