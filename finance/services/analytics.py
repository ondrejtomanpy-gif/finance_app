import pandas as pd

def compute_positions(trades: pd.DataFrame) -> pd.DataFrame:
    # BUY/SELL do pozic, DIV/CASH ignorujeme pro pozice
    t = trades[trades["type"].isin(["BUY", "SELL"])].copy()
    t["signed_qty"] = t.apply(lambda r: r["qty"] if r["type"] == "BUY" else -r["qty"], axis=1)
    t["signed_cost"] = t.apply(lambda r: (r["qty"] * r["price"] + r["fee"]) if r["type"] == "BUY"
                               else -(r["qty"] * r["price"]) - r["fee"], axis=1)

    agg = t.groupby("symbol", as_index=False).agg(
        qty=("signed_qty", "sum"),
        net_cost=("signed_cost", "sum"),
    )
    agg["avg_cost"] = agg.apply(lambda r: (r["net_cost"] / r["qty"]) if r["qty"] != 0 else 0.0, axis=1)
    return agg.sort_values("symbol")

def compute_cashflow(trades: pd.DataFrame) -> pd.DataFrame:
    # jednoduchý cashflow view
    tf = trades.copy()
    tf["amount"] = 0.0
    tf.loc[tf["type"] == "CASHIN", "amount"] = tf["price"]  # u CASHIN dáte qty=1, price=vklad
    tf.loc[tf["type"] == "CASHOUT", "amount"] = -tf["price"]
    tf.loc[tf["type"] == "DIV", "amount"] = tf["price"]
    tf.loc[tf["type"].isin(["BUY", "SELL"]), "amount"] = 0.0
    return tf.groupby("type", as_index=False)["amount"].sum().sort_values("type")
