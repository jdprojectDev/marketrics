from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from marketrics.db.base import Base
from marketrics.db.models.exchange import Exchange

class Instrument(Base):
    __tablename__ = "instrument"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticker: Mapped[str] = mapped_column(String(10), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=True)
    sector: Mapped[str] = mapped_column(String(100), nullable=True)
    industry: Mapped[str] = mapped_column(String(100), nullable=True)

    exchange_id: Mapped[int] = mapped_column(
        ForeignKey("exchange.id"),
        nullable=False
    )

    exchange: Mapped[Exchange] = relationship()
