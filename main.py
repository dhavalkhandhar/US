# main.py
# This script sends live trading alerts based on a scalping strategy to Telegram.
# It uses a predefined list of US market symbols for forex, crypto, and commodities,
# calculates indicators, and generates alerts based on a flexible scoring system.

import time
import asyncio
import telegram
import yfinance as yf
from scraper import fetch_trading_symbols
from indicators import calculate_indicators, supertrend
from patterns import detect_candlestick_patterns
from tv_data import fetch_5min_ohlc

# IMPORTANT: Replace with your actual Bot Token and Chat ID.
# If these are not set correctly, the script will not send alerts.
BOT_TOKEN = '7528746656:AAENOWmKLDpuHXaxZjr1Djsj-lzBzUxjQmw'  # Replace with your actual bot token
CHAT_ID = '618924717'    # Replace with your actual chat ID
bot = telegram.Bot(token=BOT_TOKEN)

# Global list to track active trades (simplified for this alert bot instance)
active_trades = []

async def send_alert(stock, signal_type, reasons, price, sl=None, tp=None, rank="", score=None):
    """(Async) Formats and sends a trade alert to the Telegram channel."""
    if BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE' or CHAT_ID == 'YOUR_CHAT_ID_HERE':
        print("\nERROR: Bot Token or Chat ID not configured. Please update the script.")
        return

    rank_str = f" ({rank} Signal)" if rank else ""
    title = f"🔔 **{signal_type.upper()} ALERT: {stock}**{rank_str} 🔔"

    # Format for Entry alerts (Buy or Short Sell)
    if signal_type in ["Buy", "Short Sell"]:
        score_line = f"**Confidence Score:** {score}/7" if score is not None else ""
        reason_line = f"**Confirmations:** {', '.join(reasons)}"
        price_line = f"**Entry Price:** ${price:.2f}"
        sl_line = f"**Stop-Loss:** ${sl:.2f}" if sl is not None else ""
        tp_line = f"**Take-Profit:** ${tp:.2f}" if tp is not None else ""
        message = f"{title}\n\n{score_line}\n{reason_line}\n{price_line}\n{sl_line}\n{tp_line}"
    else: # Format for Exit alerts
        reason_line = f"**Exit Reason:** {', '.join(reasons)}"
        price_line = f"**Exit Price:** ${price:.2f}"
        message = f"{title}\n\n{reason_line}\n{price_line}"
        
    await bot.send_message(chat_id=CHAT_ID, text=message, parse_mode='Markdown')

async def analyze_and_alert():
    """
    Main function to analyze symbols and send alerts.
    The logic is now based on a scalping strategy with a scoring system.
    """
    print("🚀 Starting analysis of US forex, crypto, and commodities...")
    try:
        # Get a list of US market symbols.
        symbols = fetch_trading_symbols()
        print(f"Analysing {len(symbols)} symbols.")

    except Exception as e:
        print(f"Error fetching symbols: {e}")
        # Fallback to a predefined list of symbols
        symbols = ["EURUSD=X", "BTC-USD", "GC=F"] 

    for stock in symbols:
        print(f"\n--- Analyzing {stock} ---")
        try:
            df = fetch_5min_ohlc(stock, period="5d", interval="5m")
            if df is None:
                print(f"Skipping {stock} due to insufficient data.")
                continue
                
            df_slice = df.iloc[-60:].copy() # Get last 60 candles for indicator analysis
            indicators = calculate_indicators(df_slice)
            patterns = detect_candlestick_patterns(df_slice)
            last_price = df_slice['close'].iloc[-1]
            
            if indicators is None:
                print(f"ℹ️ Could not calculate indicators for {stock}, skipping.")
                continue

            # --- Live Trading Logic with a Scoring System ---
            # Define scalping parameters
            STOP_LOSS_PCT = 0.005      # 0.5%
            TAKE_PROFIT_PCT = 0.01     # 1%
            SLIPPAGE_PCT = 0.0005      # 0.05%
            
            # --- Buy Signal Scoring ---
            buy_score = 0
            buy_reasons = []

            if indicators["EMA_Crossover"] == "Bullish":
                buy_score += 1
                buy_reasons.append("EMA Crossover (Bullish)")
            if indicators["MACD_Signal"] == "Bullish":
                buy_score += 1
                buy_reasons.append("MACD Crossover (Bullish)")
            if indicators["Supertrend"] == "Buy":
                buy_score += 1
                buy_reasons.append("Supertrend Buy")
            if patterns["Bullish_Engulfing"]:
                buy_score += 1
                buy_reasons.append("Pattern: Bullish Engulfing")
            if patterns["Piercing_Pattern"]:
                buy_score += 1
                buy_reasons.append("Pattern: Piercing Pattern")
            if patterns["Hammer"]:
                buy_score += 1
                buy_reasons.append("Pattern: Hammer")
            if indicators["Bollinger_Squeeze"] == "Breakout_Bullish":
                buy_score += 1
                buy_reasons.append("Bollinger Breakout (Bullish)")
            
            print(f"  - Buy Signal Score: {buy_score}")
            if buy_score >= 3:
                # Define entry and risk management levels
                entry_price = last_price * (1 + SLIPPAGE_PCT)
                sl = entry_price * (1 - STOP_LOSS_PCT)
                tp = entry_price * (1 + TAKE_PROFIT_PCT)

                await send_alert(stock, "Buy", buy_reasons, entry_price, sl, tp, "High Confidence", score=buy_score)
                print(f"✅ Buy alert sent for {stock} with a score of {buy_score}.")

            # --- Short Sell Signal Scoring ---
            short_score = 0
            short_reasons = []

            if indicators["EMA_Crossover"] == "Bearish":
                short_score += 1
                short_reasons.append("EMA Crossover (Bearish)")
            if indicators["MACD_Signal"] == "Bearish":
                short_score += 1
                short_reasons.append("MACD Crossover (Bearish)")
            if indicators["Supertrend"] == "Sell":
                short_score += 1
                short_reasons.append("Supertrend Sell")
            if patterns["Bearish_Engulfing"]:
                short_score += 1
                short_reasons.append("Pattern: Bearish Engulfing")
            if patterns["Dark_Cloud_Cover"]:
                short_score += 1
                short_reasons.append("Pattern: Dark Cloud Cover")
            if patterns["Shooting_Star"]:
                short_score += 1
                short_reasons.append("Pattern: Shooting Star")
            if indicators["Bollinger_Squeeze"] == "Breakout_Bearish":
                short_score += 1
                short_reasons.append("Bollinger Breakout (Bearish)")

            print(f"  - Short Sell Signal Score: {short_score}")
            if short_score >= 3:
                # Define entry and risk management levels
                entry_price = last_price * (1 - SLIPPAGE_PCT)
                sl = entry_price * (1 + STOP_LOSS_PCT)
                tp = entry_price * (1 - TAKE_PROFIT_PCT)
                
                await send_alert(stock, "Short Sell", short_reasons, entry_price, sl, tp, "High Confidence", score=short_score)
                print(f"✅ Short Sell alert sent for {stock} with a score of {short_score}.")
            
            if buy_score < 3 and short_score < 3:
                print(f"  - No signal for {stock} (scores: Buy={buy_score}, Short={short_score}).")


        except Exception as e:
            print(f"Error analyzing {stock}: {e}")

async def main():
    if BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE' or CHAT_ID == 'YOUR_CHAT_ID_HERE':
        print("Please configure your Telegram BOT_TOKEN and CHAT_ID to start receiving alerts.")
        return

    while True:
        await analyze_and_alert()
        print("\nSleeping for 5 minutes before the next run...")
        await asyncio.sleep(300) # Sleep for 5 minutes

if __name__ == "__main__":
    asyncio.run(main())
