from datetime import datetime, time
from decimal import Decimal

from fastapi import Depends
from fastapi_users.db import SQLAlchemyBaseUserTableUUID, SQLAlchemyUserDatabase
from sqlalchemy import (CheckConstraint,
                        String,
                        Integer,
                        DECIMAL,
                        DateTime,
                        Time,
                        Boolean,
                        ForeignKey,
                        func)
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
    precision: int = 9
    markup_precision: int = 5
    scale: int = 2
    geo_title: int = 60
    street: int = 30
    apartment: int = 15
    postal_code: int = 8


class Base(DeclarativeBase):
    pass


class BaseMixin:
    id: Mapped[int] = mapped_column(primary_key=True)


class PhoneMixin(BaseMixin):
    phone: Mapped[str] = mapped_column(String(FieldLen.phone))

    __table_args__ = (
        CheckConstraint(f"char_length(phone) = {FieldLen.phone}",
                        name="phone_length"),
    )


class TitleMixin(BaseMixin):
    title: Mapped[str] = mapped_column(String(FieldLen.max_name))


class PriceMixin:
    price: Mapped[Decimal] = mapped_column(DECIMAL(FieldLen.precision,
                                                   FieldLen.scale))


class ItemMixin(TitleMixin, PriceMixin):
    stock: Mapped[int] = mapped_column(Integer)

    __table_args__ = (CheckConstraint("stock > 0", name="stock_length"),)


class OrderRelationMixin(BaseMixin):
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"),
                                          primary_key=True)


class Customer(SQLAlchemyBaseUserTableUUID, Base):
    __tablename__ = "customers"

    info: Mapped["CustomerInfo"] = relationship(back_populates="customer",
                                                cascade="all, delete-orphan")
    orders: Mapped[list["Order"]] = relationship(back_populates="customer",
                                                 cascade="all, delete-orphan")


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, Customer)


class Address(Base, BaseMixin):
    __tablename__ = "addresses"

    region: Mapped[str] = mapped_column(String(FieldLen.geo_title))
    city: Mapped[str] = mapped_column(String(FieldLen.geo_title))
    street: Mapped[str] = mapped_column(String(FieldLen.street))
    apartment: Mapped[str] = mapped_column(String(FieldLen.apartment))
    postal_code: Mapped[str] = mapped_column(String(FieldLen.postal_code))

    bakery: Mapped["Bakery"] = relationship(back_populates="address",
                                            cascade="all, delete-orphan")
    orders: Mapped[list["Order"]] = relationship(back_populates="address",
                                                 cascade="all, delete-orphan")
    customer_info_relation: Mapped[list["AddressToCustomerInfo"]] = relationship(
        back_populates="customer_info", cascade="all, delete-orphan"
    )


class CustomerInfo(Base, PhoneMixin):
    __tablename__ = "customers_info"

    first_name: Mapped[str] = mapped_column(String(FieldLen.max_name))
    middle_name: Mapped[str] = mapped_column(String(FieldLen.max_name))
    last_name: Mapped[str] = mapped_column(String(FieldLen.max_name))
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"),
                                             unique=True)

    customer: Mapped["Customer"] = relationship(back_populates="info")
    addresses_relation: Mapped[list["AddressToCustomerInfo"]] = relationship(
        back_populates="customer_info_id", cascade="all, delete-orphan"
    )

    __table_args__ = (
        *PhoneMixin.__table_args__,
        CheckConstraint(f"char_length(first_name) >= {FieldLen.min_name}"),
        CheckConstraint(f"char_length(middle_name) >= {FieldLen.min_name}"),
        CheckConstraint(f"char_length(last_name) >= {FieldLen.min_name}")
    )


class AddressToCustomerInfo(Base, BaseMixin):
    __tablename__ = "address_to_customer"

    customer_info_id: Mapped[int] = mapped_column(ForeignKey("customers_info.id"))
    address_id: Mapped[int] = mapped_column(ForeignKey("addresses.id"))

    customer_info: Mapped["CustomerInfo"] = relationship(
        back_populates="addresses_relation"
    )
    address: Mapped["Address"] = relationship(
        back_populates="customer_info_relation"
    )


class ItemType(Base, TitleMixin):
    __tablename__ = "item_types"

    drink_types: Mapped["DrinkType"] = relationship(back_populates="item_type",
                                                    cascade="all, delete-orphan")
    bakery_types: Mapped["BakeryType"] = relationship(back_populates="item_type",
                                                      cascade="all, delete-orphan")


class Size(Base, TitleMixin):
    __tablename__ = "sizes"


class DrinkType(Base, TitleMixin):
    __tablename__ = "drink_types"

    item_type_id: Mapped[int] = mapped_column(ForeignKey("item_types.id"))

    item_type: Mapped["ItemType"] = relationship(back_populates="drink_types")
    sizes: Mapped[list["DrinkTypeToSize"]] = relationship(
        back_populates="drink_types",
        cascade="all, delete-orphan"
    )
    drinks: Mapped[list["Drink"]] = relationship(back_populates="drink_type",
                                                 cascade="all, delete-orphan")


class DrinkTypeToSize(Base):
    __tablename__ = "drink_sizes"

    drink_type_id: Mapped[int] = mapped_column(ForeignKey("drink_types.id"),
                                               primary_key=True)
    size_id: Mapped[int] = mapped_column(ForeignKey("sizes.id"),
                                         primary_key=True)
    markup: Mapped[Decimal] = mapped_column(DECIMAL(FieldLen.markup_precision,
                                                    FieldLen.scale))

    drink_type: Mapped["DrinkType"] = relationship(back_populates="sizes")
    size: Mapped["Size"] = relationship()


class Drink(Base, ItemMixin):
    __tablename__ = "drinks"

    drink_type_id: Mapped[int] = mapped_column(ForeignKey("drink_types.id"))

    drink_type: Mapped["DrinkType"] = relationship(back_populates="drinks")
    orders_relation: Mapped[list["OrderToDrink"]] = relationship(
        back_populates="drink"
    )


class BakeryType(Base, TitleMixin):
    __tablename__ = "bakery_types"

    item_type_id: Mapped[int] = mapped_column(ForeignKey("item_types.id"))

    item_type: Mapped["ItemType"] = relationship(back_populates="bakery_types")
    bakery_items: Mapped[list["BakeryItem"]] = relationship(
        back_populates="bakery_type",
        cascade="all, delete-orphan"
    )


class BakeryItem(Base, ItemMixin):
    __tablename__ = "bakery_items"

    bakery_type_id: Mapped[int] = mapped_column(ForeignKey("bakery_types.id"))

    bakery_type: Mapped["BakeryType"] = relationship(back_populates="bakery")
    orders_relation: Mapped[list["OrderToBakeryItem"]] = relationship(
        back_populates="bakery_item"
    )


class Schedule(Base, BaseMixin):
    __tablename__ = "schedules"

    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)

    bakeries: Mapped[list["Bakery"]] = relationship(back_populates="schedule",
                                                    cascade="all, delete-orphan")


class Bakery(Base, PhoneMixin):
    __tablename__ = "bakeries"

    address_id: Mapped[int] = mapped_column(ForeignKey("addresses.id"),
                                            unique=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id",
                                                        ondelete="SET NULL"),
                                             nullable=True)

    address: Mapped["Address"] = relationship(back_populates="bakery")
    schedule: Mapped["Schedule"] = relationship(back_populates="bakeries")


class Payment(Base, TitleMixin):
    __tablename__ = "payments"

    orders: Mapped[list["Order"]] = relationship(back_populates="payment")


class Delivery(Base, TitleMixin, PriceMixin):
    __tablename__ = "deliveries"

    orders: Mapped[list["Order"]] = relationship(back_populates="delivery")


class Status(Base, TitleMixin):
    __tablename__ = "statuses"

    orders: Mapped[list["Order"]] = relationship(back_populates="status")


class Order(Base, BaseMixin, PriceMixin):
    __tablename__ = "orders"

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                 server_default=func.now(),
                                                 nullable=False)
    finished_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    is_paid: Mapped[bool] = mapped_column(Boolean)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    address_id: Mapped[int] = mapped_column(ForeignKey("addresses.id"))
    payment_id: Mapped[int] = mapped_column(ForeignKey("payments.id",
                                                       ondelete="SET NULL"),
                                            nullable=True)
    delivery_id: Mapped[int] = mapped_column(ForeignKey("deliveries.id",
                                                        ondelete="SET NULL"),
                                             nullable=True)
    status_id: Mapped[int] = mapped_column(ForeignKey("statuses.id",
                                                      ondelete="SET NULL"),
                                           nullable=True)

    customer: Mapped["Customer"] = relationship(back_populates="orders")
    address: Mapped["Address"] = relationship(back_populates="orders")
    payment: Mapped["Payment"] = relationship(back_populates="orders")
    delivery: Mapped["Delivery"] = relationship(back_populates="orders")
    status: Mapped["Status"] = relationship(back_populates="orders")
    drinks_relation: Mapped[list["OrderToDrink"]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )
    bakery_items_relation: Mapped[list["OrderToBakeryItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )


class OrderToDrink(Base, OrderRelationMixin):
    __tablename__ = "order_to_drink"

    drink_id: Mapped[int] = mapped_column(ForeignKey("drinks.id"),
                                          primary_key=True)

    order: Mapped["Order"] = relationship(back_populates="drinks_relation")
    drink: Mapped["Drink"] = relationship(back_populates="orders_relation")


class OrderToBakeryItem(Base, OrderRelationMixin):
    __tablename__ = "order_to_bakery_item"

    bakery_item_id: Mapped[int] = mapped_column(ForeignKey("bakery_items.id"),
                                                primaery_key=True)

    order: Mapped["Order"] = relationship(back_populates="bakery_items_relation")
    bakery_item: Mapped["BakeryItem"] = relationship(back_populates="orders_relation")
