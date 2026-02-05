import streamlit as st
import pandas as pd
from datetime import date
from dotenv import load_dotenv

from finance.db import Base, get_engine, SessionLocal
from finance.repository import add_transaction, get_all_transactions, delete_transaction

# --- KONFIGURACE ---
st.set_page_config(page_title="Rodinné Finance", layout="wide", page_icon="💰")

# --- UI CLEANUP (White-labeling) ---
# Strategický krok: Odstranění "vývojářského šumu" pro čistý uživatelský zážitek.
# Skryjeme tlačítko Deploy, Menu a Footer.
hide_streamlit_style = """
<style>
/* Skryje horní lištu (header), kde je Deploy a Menu */
header {visibility: hidden !important;}
/* Skryje patičku 'Made with Streamlit' */
footer {visibility: hidden !important;}
/* Skryje specifické menu prvky, pokud by header zůstal */
#MainMenu {visibility: hidden;}
</style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

load_dotenv()

# Inicializace DB (pokud neexistuje)
engine = get_engine()
Base.metadata.create_all(bind=engine)

# Definice kategorií pro selectboxy
TYPES = ["VÝDAJ", "PŘÍJEM", "INVESTICE", "SPOŘENÍ"]
CATEGORIES = {
    "VÝDAJ": ["Jídlo & Potraviny", "Bydlení & Energie", "Doprava", "Zábava", "Děti", "Oblečení", "Ostatní"],
    "PŘÍJEM": ["Mzda - On", "Mzda - Ona", "Podnikání", "Bonusy", "Ostatní"],
    "INVESTICE": ["ETF / Akcie", "Krypto", "Nemovitosti"],
    "SPOŘENÍ": ["Rezerva", "Dovolená", "Nový vůz"]
}
USERS = ["Společné", "Manžel", "Manželka"]

# --- SIDEBAR: VSTUPNÍ FORMULÁŘ ---
with st.sidebar:
    st.header("➕ Nová transakce")
    
    # Formulář
    with st.form("add_tx_form", clear_on_submit=True):
        col_date, col_who = st.columns(2)
        tx_date = col_date.date_input("Datum", value=date.today())
        tx_who = col_who.selectbox("Kdo", USERS)
        
        tx_type = st.selectbox("Typ pohybu", TYPES)
        
        # Dynamické kategorie podle typu (zjednodušeně pro Streamlit form zobrazíme vše nebo obecné)
        # V MVP zobrazíme prostý selectbox, který uživatel vybere
        tx_cat = st.selectbox("Kategorie", CATEGORIES.get(tx_type, CATEGORIES["VÝDAJ"]))
        
        tx_amount = st.number_input("Částka (CZK)", min_value=0.0, step=100.0)
        tx_note = st.text_input("Poznámka (nepovinné)")
        
        submitted = st.form_submit_button("💾 Uložit transakci", type="primary")
        
        if submitted:
            if tx_amount > 0:
                with SessionLocal() as db:
                    add_transaction(
                        db, 
                        date=tx_date.strftime("%Y-%m-%d"),
                        type=tx_type,
                        category=tx_cat,
                        amount=tx_amount,
                        who=tx_who,
                        note=tx_note
                    )
                st.success("Uloženo!")
                st.rerun()
            else:
                st.error("Částka musí být větší než 0.")

# --- HLAVNÍ DASHBOARD ---
st.title("🏡 Rodinné Cashflow")

# 1. Načtení dat
with SessionLocal() as db:
    data = get_all_transactions(db)

if not data:
    st.info("👋 Vítejte! Zatím zde nejsou žádná data. Začněte přidáním první transakce v levém menu.")
    st.stop()

# Převod na DataFrame pro analytiku
df = pd.DataFrame([{
    "id": d.id, "date": d.date, "type": d.type, 
    "category": d.category, "amount": d.amount, 
    "who": d.who, "note": d.note
} for d in data])

df["date"] = pd.to_datetime(df["date"])
df["month"] = df["date"].dt.strftime("%Y-%m") # Pro měsíční agregaci

# --- KPI SEKCE ---
# Filtry pro aktuální měsíc
current_month = date.today().strftime("%Y-%m")
df_month = df[df["month"] == current_month]

# Výpočty
income = df_month[df_month["type"] == "PŘÍJEM"]["amount"].sum()
expenses = df_month[df_month["type"] == "VÝDAJ"]["amount"].sum()
invested = df_month[df_month["type"].isin(["INVESTICE", "SPOŘENÍ"])]["amount"].sum()
balance = income - expenses - invested

k1, k2, k3, k4 = st.columns(4)
k1.metric("Příjmy (Tento měsíc)", f"{income:,.0f} Kč")
k2.metric("Výdaje (Tento měsíc)", f"{expenses:,.0f} Kč", delta=f"-{expenses/income:.1%}" if income > 0 else None)
k3.metric("Investováno/Uspořeno", f"{invested:,.0f} Kč", delta=f"{invested/income:.1%}" if income > 0 else None)
k4.metric("Bilance (Cashflow)", f"{balance:,.0f} Kč", delta_color="normal")

st.divider()

# --- GRAFICKÁ SEKCE ---
col_charts_1, col_charts_2 = st.columns([2, 1])

with col_charts_1:
    st.subheader("📊 Příjmy vs. Výdaje v čase")
    # Pivot pro graf: Index=Mesic, Columns=Type, Values=Amount
    chart_data = df.pivot_table(index="month", columns="type", values="amount", aggfunc="sum", fill_value=0)
    st.bar_chart(chart_data)

with col_charts_2:
    st.subheader("🥧 Struktura výdajů")
    # Pouze výdaje
    expenses_df = df[df["type"] == "VÝDAJ"]
    if not expenses_df.empty:
        exp_by_cat = expenses_df.groupby("category")["amount"].sum().sort_values(ascending=False)
        st.dataframe(exp_by_cat, use_container_width=True)
        # Jednoduchý bar chart místo pie chartu (Streamlit nativně pie neumí tak hezky bez plotly)
        st.bar_chart(exp_by_cat)
    else:
        st.caption("Žádné výdaje k zobrazení.")

# --- DETAILNÍ TABULKA ---
st.divider()
st.subheader("📝 Historie transakcí")

# Editovatelný grid (umožňuje mazat/upravovat v budoucnu, teď jen zobrazit)
column_config = {
    "amount": st.column_config.NumberColumn("Částka", format="%d Kč"),
    "date": st.column_config.DateColumn("Datum"),
}

# Zobrazit posledních 20 transakcí
st.dataframe(
    df.sort_values("date", ascending=False).head(50), 
    use_container_width=True,
    hide_index=True,
    column_config=column_config
)

# Možnost smazat poslední transakci (omyl)
with st.expander("Správa dat (Opravy)"):
    st.write("Potřebuješ smazat poslední záznam?")
    if not df.empty:
        last_tx = df.iloc[0] # Protože řadíme desc v DB callu, ale df může být jinak. Vezmeme podle ID max.
        last_id = df["id"].max()
        if st.button(f"Smazat transakci ID {last_id}"):
            with SessionLocal() as db:
                delete_transaction(db, int(last_id))
            st.success("Smazáno!")
            st.rerun()