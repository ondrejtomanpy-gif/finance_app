from sqlalchemy import String, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base
from datetime import datetime

class Transaction(Base):
    __tablename__ = "transactions"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[str] = mapped_column(String(10))  # YYYY-MM-DD
    type: Mapped[str] = mapped_column(String(20))  # PŘÍJEM, VÝDAJ, INVESTICE, SPOŘENÍ
    category: Mapped[str] = mapped_column(String(50)) # Jídlo, Bydlení, Mzda...
    amount: Mapped[float] = mapped_column(Float) # Vždy kladné číslo, znaménko řešíme logikou
    who: Mapped[str] = mapped_column(String(50)) # Manžel, Manželka, Společné
    note: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[str] = mapped_column(String(30), default=lambda: str(datetime.now()))

# Poznámka: Původní tabulky 'instruments' a 'trades' pro tuto verzi nepotřebujeme, 
# ale v DB souboru mohou zůstat, pokud bys je chtěl v budoucnu oživit.