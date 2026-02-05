from sqlalchemy.orm import Session
from sqlalchemy import select, func
from .models import Transaction

def add_transaction(db: Session, date: str, type: str, category: str, amount: float, who: str, note: str):
    """Vloží jednu manuální transakci."""
    t = Transaction(
        date=date,
        type=type,
        category=category,
        amount=amount,
        who=who,
        note=note
    )
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

def get_all_transactions(db: Session):
    """Vrátí všechny transakce seřazené od nejnovější."""
    return db.execute(select(Transaction).order_by(Transaction.date.desc())).scalars().all()

def delete_transaction(db: Session, transaction_id: int):
    """Smaže transakci podle ID (pro případ překlepu)."""
    t = db.get(Transaction, transaction_id)
    if t:
        db.delete(t)
        db.commit()