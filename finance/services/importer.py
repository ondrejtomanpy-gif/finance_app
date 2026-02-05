import pandas as pd
import streamlit as st

REQUIRED_COLUMNS = ["date", "symbol", "qty", "price", "type"]

def load_trades_csv(file_buffer) -> pd.DataFrame:
    """
    Načte CSV, validuje sloupce a normalizuje data pro DB.
    """
    try:
        df = pd.read_csv(file_buffer)
    except Exception as e:
        raise ValueError(f"Nelze přečíst CSV: {e}")

    # 1. Validace sloupců
    df.columns = [c.lower().strip() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"CSV chybí sloupce: {', '.join(missing)}")

    # 2. Doplnění nepovinných s defaulty
    if "fee" not in df.columns:
        df["fee"] = 0.0
    if "currency" not in df.columns:
        df["currency"] = "USD"
    
    # 3. Konverze typů (Data Cleaning)
    # Odstranění prázdných znaků u stringů
    df["symbol"] = df["symbol"].astype(str).str.strip().str.upper()
    df["type"] = df["type"].astype(str).str.strip().str.upper()
    df["currency"] = df["currency"].astype(str).str.strip().str.upper()
    
    # Ošetření data
    try:
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    except Exception:
        raise ValueError("Sloupec 'date' nemá správný formát (očekáváno YYYY-MM-DD).")

    # Validace numerických hodnot
    for col in ["qty", "price", "fee"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    return df