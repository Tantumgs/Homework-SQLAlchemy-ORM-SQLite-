from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship, validates

Base = declarative_base()

product_category = Table(
    "product_category",
    Base.metadata,
    Column("product_id", Integer, ForeignKey("product.id"), primary_key=True),
    Column("category_id", Integer, ForeignKey("category.id"), primary_key=True),
)


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    profile = relationship(
        "CustomerProfile",
        back_populates="customer",
        uselist=False,
        cascade="all, delete-orphan",
    )
    orders = relationship("Order", back_populates="customer", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Customer(id={self.id}, username='{self.username}', email='{self.email}')>"

    @validates("username", "email", "full_name")
    def validate_strings(self, key: str, value: str) -> str:
        if not value or not value.strip():
            raise ValueError(f"{key} не может быть пустым")
        value = value.strip()
        if key == "email":
            if "@" not in value:
                raise ValueError("email должен быть валидным")
            return value.lower()
        return value


class CustomerProfile(Base):
    __tablename__ = "customer_profiles"

    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), unique=True, nullable=False)
    phone = Column(String(30), nullable=False)
    address = Column(String(255), nullable=False)
    birth_date = Column(Date, nullable=True)

    customer = relationship("Customer", back_populates="profile")

    def __repr__(self) -> str:
        return f"<CustomerProfile(customer_id={self.customer_id}, phone='{self.phone}')>"

    @validates("phone", "address")
    def validate_contact_fields(self, key: str, value: str) -> str:
        if not value or not value.strip():
            raise ValueError(f"{key} не может быть пустым")
        return value.strip()


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_order_total_amount_non_negative"),
    )

    id = Column(Integer, primary_key=True)
    order_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    status = Column(String(30), nullable=False, default="pending")
    total_amount = Column(Float, nullable=False)

    customer = relationship("Customer", back_populates="orders")

    def __repr__(self) -> str:
        return f"<Order(id={self.id}, customer_id={self.customer_id}, total_amount={self.total_amount})>"

    @validates("status")
    def validate_status(self, key: str, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("status не может быть пустым")
        return value.strip()


class Product(Base):
    __tablename__ = "product"

    id = Column(Integer, primary_key=True)
    sku = Column(String(40), unique=True, nullable=False)
    name = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)

    categories = relationship("Category", secondary=product_category, back_populates="products")

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, sku='{self.sku}', name='{self.name}', price={self.price})>"

    @validates("sku", "name")
    def validate_product_text(self, key: str, value: str) -> str:
        if not value or not value.strip():
            raise ValueError(f"{key} не может быть пустым")
        return value.strip()

    @validates("price")
    def validate_price(self, key: str, value: float) -> float:
        if value is None or value < 0:
            raise ValueError("price не может быть отрицательной")
        return float(value)


class Category(Base):
    __tablename__ = "category"

    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    products = relationship("Product", secondary=product_category, back_populates="categories")

    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}')>"

    @validates("name")
    def validate_name(self, key: str, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("name не может быть пустым")
        return value.strip()
