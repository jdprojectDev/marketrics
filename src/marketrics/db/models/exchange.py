from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from marketrics.db.base import Base

class Exchange(Base):
    __tablename__ = 'exchange'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)