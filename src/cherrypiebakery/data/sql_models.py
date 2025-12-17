from fastapi import Depends
from fastapi_users.db import SQLAlchemyBaseUserTableUUID, SQLAlchemyUserDatabase
from sqlalchemy import CheckConstraint, String, ForeignKey
from sqlalchemy.orm import (DeclarativeBase,
                            Mapped,
                            mapped_column,
                            relationship)
from sqlalchemy.ext.asyncio import AsyncSession

from data.db_connection import get_async_session


class FieldLen:
    phone: int = 10
    min_name: int = 2
    max_name: int = 60


class Base(DeclarativeBase):
    pass


class Customer(SQLAlchemyBaseUserTableUUID, Base):
    __tablename__ = "customers"

    info: Mapped["CustomerInfo"] = relationship(back_populates="customer",
                                                cascade="all, delete-orphan")


class CustomerInfo(Base):
    __tablename__ = "customers_info"

    id: Mapped[int] = mapped_column(primary_key=True)
    phone: Mapped[str] = mapped_column(String(FieldLen.phone))
    first_name: Mapped[str] = mapped_column(String(FieldLen.max_name))
    middle_name: Mapped[str] = mapped_column(String(FieldLen.max_name))
    last_name: Mapped[str] = mapped_column(String(FieldLen.max_name))
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"),
                                             unique=True)

    customer: Mapped["Customer"] = relationship(back_populates="info")

    __table_args__ = (
        CheckConstraint(f"char_length(phone) = {FieldLen.phone}",
                        name="phone_length"),
        CheckConstraint(f"char_length(first_name) >= {FieldLen.min_name}"),
        CheckConstraint(f"char_length(middle_name) >= {FieldLen.min_name}"),
        CheckConstraint(f"char_length(last_name) >= {FieldLen.min_name}")
    )


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, Customer)
