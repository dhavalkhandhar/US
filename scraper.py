# scraper.py
# This script provides a predefined list of popular US market symbols for forex, crypto, and commodities.
# This replaces the original web scraping function, as scraping a different market's
# trending assets would require a new, complex implementation.

def fetch_trading_symbols():
    """
    Returns a static list of popular US market symbols.
    For forex, these are currency pairs with "=X" for Yahoo Finance.
    For crypto, these are typically paired with "-USD".
    For commodities, these are futures with "=F".
    """
    forex_symbols = [
        "EURUSD=X",
        "JPY=X",
        "GBPUSD=X",
        "AUDUSD=X",
        "USDCAD=X",
        "USDCHF=X"
    ]

    crypto_symbols = [
        "BTC-USD",
        "ETH-USD",
        "BNB-USD",
        "ADA-USD",
        "SOL-USD",
        "XRP-USD"
    ]

    commodities_symbols = [
        "GC=F",   # Gold Futures
        "SI=F",   # Silver Futures
        "CL=F",   # Crude Oil Futures
        "NG=F",   # Natural Gas Futures
        "ZC=F",   # Corn Futures
        "ZS=F",   # Soybeans Futures
        "ZW=F"    # Wheat Futures
    ]

    return forex_symbols + crypto_symbols + commodities_symbols
