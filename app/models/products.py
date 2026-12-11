from decimal import Decimal
from typing import Optional

from app.database import Base
from app.models.countries import Countries
from app.models.users import Users

from sqlalchemy import String, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship



class Products(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    count: Mapped[int] = mapped_column(default = 0)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))

    country_id: Mapped[Optional[int]] = mapped_column(ForeignKey("countries.id"), nullable=True)
    country: Mapped[Optional[Countries]] = relationship()

    update_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    updated_by: Mapped[Optional[Users]] = relationship()
