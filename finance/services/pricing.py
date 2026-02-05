import yfinance as yf
import streamlit as st
from collections import namedtuple

PriceData = namedtuple("PriceData", ["price", "currency"])

@st.cache_data(ttl=3600)  # Cache na 1 hodinu - optimalizace výkonu a API volání
def get_last_price(symbol: str) -> PriceData:
    """
    Stáhne poslední uzavírací cenu pro daný symbol.
    Implementuje fail-safe mechanismus: pokud selže download, vrací 0.
    """
    # Ošetření pro kryptoměny nebo specifické tickery, pokud je třeba
    # Např. pokud uživatel zadá 'BTC', yfinance často chce 'BTC-USD'
    ticker_symbol = symbol
    if symbol in ["BTC", "ETH"] and "-" not in symbol:
        ticker_symbol = f"{symbol}-USD"

    try:
        ticker = yf.Ticker(ticker_symbol)
        # Získáme historii za poslední 2 dny, abychom chytili i víkendy/svátky
        hist = ticker.history(period="5d")
        
        if hist.empty:
            return PriceData(price=0.0, currency="USD")
        
        # Vezmeme poslední dostupnou Close price
        last_price = hist["Close"].iloc[-1]
        
        # Pokus o získání měny z metadat, default USD
        info = ticker.info
        currency = info.get("currency", "USD")
        
        return PriceData(price=last_price, currency=currency)
    except Exception as e:
        print(f"Error fetching price for {symbol}: {e}")
        return PriceData(price=0.0, currency="USD")