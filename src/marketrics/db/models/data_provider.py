from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer
from marketrics.db.base import Base

class DataProvider(Base):
    __tablename__ = "data_provider"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
