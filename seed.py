from datetime import date

from crud import create_category, create_customer, create_order, create_product


def seed_data(session) -> None:
    """Заполняет базу данными, если их ещё нет."""
    outerwear = create_category(session, "Outerwear", "Теплая сезонная верхняя одежда.")
    nightwear = create_category(session, "Nightwear", "Удобная одежда для сна и отдыха.")
    footwear = create_category(session, "Footwear", "Кроссовки, сандалии и ботинки.")

    create_product(
        session,
        sku="HND-001",
        name="Heritage Denim Jacket",
        description="Classic denim jacket with espresso stitching and relaxed fit.",
        price=89.5,
        category_names=[outerwear.name],
    )
    create_product(
        session,
        sku="SLP-203",
        name="Silk Pajama Set",
        description="Smooth silk night set with shirt and full-length trousers.",
        price=64.99,
        category_names=[nightwear.name],
    )
    create_product(
        session,
        sku="STR-110",
        name="Street Runner Sneakers",
        description="Lightweight runners designed for city streets and everyday wear.",
        price=129.0,
        category_names=[footwear.name, outerwear.name],
    )

    alice = create_customer(
        session,
        username="alice_w",
        email="alice.wilson@example.com",
        full_name="Alice Wilson",
        profile_data={
            "phone": "555-0198",
            "address": "12 Cherry Lane, Springfield",
            "birth_date": date(1988, 6, 14),
        },
    )
    bruno = create_customer(
        session,
        username="bruno.lee",
        email="bruno.lee@example.com",
        full_name="Bruno Lee",
        profile_data={
            "phone": "555-0246",
            "address": "210 Oak Street, Rivertown",
            "birth_date": date(1992, 9, 3),
        },
    )
    maria = create_customer(
        session,
        username="maria.gomez",
        email="maria.gomez@example.com",
        full_name="Maria Gomez",
        profile_data={
            "phone": "555-0312",
            "address": "76 Maple Avenue, Lakeside",
            "birth_date": date(1990, 1, 22),
        },
    )

    create_order(session, alice.id, total_amount=154.49, status="completed")
    create_order(session, alice.id, total_amount=129.0, status="shipped")
    create_order(session, bruno.id, total_amount=64.99, status="pending")
    create_order(session, maria.id, total_amount=214.5, status="completed")

    print("Данные заполнены.")
