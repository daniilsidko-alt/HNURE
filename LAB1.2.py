def calculate_revenue(sales: list) -> dict:
    revenue = {}
    for sale in sales:
        product = sale["продукт"]
        revenue[product] = revenue.get(product, 0) + sale["кількість"] * sale["ціна"]
    return revenue


sales = [
    {"продукт": "ноутбук", "кількість": 2, "ціна": 800},
    {"продукт": "мишка", "кількість": 15, "ціна": 20},
    {"продукт": "клавіатура", "кількість": 10, "ціна": 45},
    {"продукт": "мишка", "кількість": 10, "ціна": 20},
    {"продукт": "монітор", "кількість": 3, "ціна": 250},
    {"продукт": "клавіатура", "кількість": 5, "ціна": 45},
]

revenue = calculate_revenue(sales)
print("Дохід за продуктами:", revenue)

top_products = [product for product, total in revenue.items() if total > 1000]
print("Продукти з доходом більше 1000:", top_products)