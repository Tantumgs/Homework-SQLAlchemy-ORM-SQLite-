from database import SessionLocal, create_database
from seed import seed_data
from crud import (
    delete_customer,
    delete_product,
    find_customers_by_username,
    get_category_by_name,
    get_customer_by_email,
    get_customer_by_id,
    get_customer_orders,
    get_product_by_sku,
    get_products_by_category,
    update_customer,
    update_product,
    get_or_create,
)
from models import Category


def print_section(title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def main() -> None:
    create_database()

    with SessionLocal() as session:
        seed_data(session)

        print_section("Поиск по ID")
        customer = get_customer_by_id(session, 1)
        print("Клиент #1:", customer)
        product = get_product_by_sku(session, "HND-001")
        print("Товар по артикулу HND-001:", product)

        print_section("Поиск по другому полю")
        customer_by_email = get_customer_by_email(session, "alice.wilson@example.com")
        print("Клиент по email:", customer_by_email)
        category = get_category_by_name(session, "Footwear")
        print("Категория по названию:", category)

        print_section("Связанные данные: заказы клиента")
        orders = get_customer_orders(session, customer.id)
        for order in orders:
            print(order)

        print_section("Фильтрация по связи: товары в категории")
        footwear_products = get_products_by_category(session, "Footwear")
        for item in footwear_products:
            print(item, "категории=", [category.name for category in item.categories])

        print_section("Обновление данных")
        updated_customer = update_customer(session, customer.id, full_name="Alice M. Wilson")
        print("Обновлённый клиент:", updated_customer)
        updated_product = update_product(session, product.id, price=94.95)
        print("Обновлённый товар:", updated_product)

        print_section("Удаление данных")
        if delete_product(session, product.id):
            print(f"Удалён товар id={product.id}")
        if delete_customer(session, 3):
            print("Удалён клиент id=3")

        print_section("Дополнительные запросы")
        found_customers = find_customers_by_username(session, "bruno")
        print("Клиенты, содержащие 'bruno' в username:", found_customers)

        new_category, created = get_or_create(
            session,
            Category,
            name="Travel Essentials",
            defaults={"description": "Сезонные аксессуары для путешествий."},
        )
        print(f"get_or_create категория Travel Essentials создана={created}", new_category)

        print_section("Итоговый список категорий")
        for row in session.query(Category).order_by(Category.name):
            print(row)

    print("\nДемонстрация завершена. Файл базы данных: shop.db.")


if __name__ == "__main__":
    main()
