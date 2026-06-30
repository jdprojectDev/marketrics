from sqlalchemy import Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from marketrics.db.base import Base


class Indicator(Base):
    __tablename__ = "indicator"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    __table_args__ = (
        Index("idx_indicator_name", "name", unique=True),
    )
