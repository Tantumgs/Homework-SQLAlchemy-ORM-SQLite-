from datetime import datetime
from typing import Any, Dict, Optional, Tuple

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models


def get_or_create(
    session: Session,
    model: Any,
    defaults: Optional[Dict[str, Any]] = None,
    **kwargs,
) -> Tuple[Any, bool]:
    existing = session.query(model).filter_by(**kwargs).first()
    if existing:
        return existing, False

    params = {**kwargs, **(defaults or {})}
    instance = model(**params)
    session.add(instance)
    try:
        session.commit()
        session.refresh(instance)
        return instance, True
    except IntegrityError:
        session.rollback()
        existing = session.query(model).filter_by(**kwargs).first()
        if existing:
            return existing, False
        raise


def create_customer(
    session: Session,
    username: str,
    email: str,
    full_name: str,
    profile_data: Optional[Dict[str, Any]] = None,
) -> models.Customer:
    normalized_email = email.strip().lower()
    customer = session.query(models.Customer).filter_by(email=normalized_email).first()
    if customer:
        return customer

    profile_data = profile_data or {}
    customer = models.Customer(
        username=username,
        email=normalized_email,
        full_name=full_name,
    )
    if profile_data:
        customer.profile = models.CustomerProfile(
            phone=profile_data["phone"],
            address=profile_data["address"],
            birth_date=profile_data.get("birth_date"),
        )

    session.add(customer)
    session.commit()
    session.refresh(customer)
    return customer


def get_customer_by_id(session: Session, customer_id: int) -> Optional[models.Customer]:
    return session.get(models.Customer, customer_id)


def get_customer_by_email(session: Session, email: str) -> Optional[models.Customer]:
    return session.query(models.Customer).filter(models.Customer.email == email.strip().lower()).first()


def update_customer(session: Session, customer_id: int, **updates: Any) -> Optional[models.Customer]:
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        return None
    for field, value in updates.items():
        setattr(customer, field, value)
    session.commit()
    session.refresh(customer)
    return customer


def delete_customer(session: Session, customer_id: int) -> bool:
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        return False
    session.delete(customer)
    session.commit()
    return True


def create_category(session: Session, name: str, description: Optional[str] = None) -> models.Category:
    category, _ = get_or_create(
        session,
        models.Category,
        defaults={"description": description or ""},
        name=name,
    )
    return category


def get_category_by_name(session: Session, name: str) -> Optional[models.Category]:
    return session.query(models.Category).filter(models.Category.name == name.strip()).first()


def create_product(
    session: Session,
    sku: str,
    name: str,
    description: str,
    price: float,
    category_names: Optional[list[str]] = None,
) -> models.Product:
    product, created = get_or_create(
        session,
        models.Product,
        defaults={"name": name, "description": description, "price": price},
        sku=sku,
    )
    if created and category_names:
        product.categories = [create_category(session, category_name) for category_name in category_names]
        session.commit()
        session.refresh(product)
    return product


def get_product_by_id(session: Session, product_id: int) -> Optional[models.Product]:
    return session.get(models.Product, product_id)


def get_product_by_sku(session: Session, sku: str) -> Optional[models.Product]:
    return session.query(models.Product).filter(models.Product.sku == sku.strip()).first()


def update_product(session: Session, product_id: int, **updates: Any) -> Optional[models.Product]:
    product = get_product_by_id(session, product_id)
    if not product:
        return None
    for field, value in updates.items():
        setattr(product, field, value)
    session.commit()
    session.refresh(product)
    return product


def delete_product(session: Session, product_id: int) -> bool:
    product = get_product_by_id(session, product_id)
    if not product:
        return False
    session.delete(product)
    session.commit()
    return True


def create_order(
    session: Session,
    customer_id: int,
    total_amount: float,
    status: str = "pending",
    order_date: Optional[datetime] = None,
) -> models.Order:
    order = models.Order(
        customer_id=customer_id,
        total_amount=total_amount,
        status=status,
        order_date=order_date or datetime.utcnow(),
    )
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


def get_order_by_id(session: Session, order_id: int) -> Optional[models.Order]:
    return session.get(models.Order, order_id)


def get_customer_orders(session: Session, customer_id: int) -> list[models.Order]:
    return (
        session.query(models.Order)
        .filter(models.Order.customer_id == customer_id)
        .order_by(models.Order.order_date)
        .all()
    )


def get_products_by_category(session: Session, category_name: str) -> list[models.Product]:
    category = get_category_by_name(session, category_name)
    return category.products if category else []


def find_customers_by_username(session: Session, username: str) -> list[models.Customer]:
    return session.query(models.Customer).filter(models.Customer.username.ilike(f"%{username.strip()}%")) .all()


def list_customers(session: Session) -> list[models.Customer]:
    return session.query(models.Customer).order_by(models.Customer.joined_at).all()
