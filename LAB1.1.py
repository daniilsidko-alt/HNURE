def update_inventory(inventory: dict, product: str, quantity: int) -> None:
    if quantity < 0:
        if product not in inventory:
            print(f"Помилка: продукту '{product}' немає на складі.")
            return
        if inventory[product] + quantity < 0:
            print(f"Помилка: на складі лише {inventory[product]} шт. '{product}', "
                  f"неможливо видалити {-quantity}.")
            return
    inventory[product] = inventory.get(product, 0) + quantity


inventory = {"абрикоси": 20, "гумка": 4, "молоко": 10, "яйця": 3}
print("Початковий склад:", inventory)

update_inventory(inventory, "абрикоси", -5)
update_inventory(inventory, "гумка", 10)
update_inventory(inventory, "сир", 2)
update_inventory(inventory, "яйця", -10)
update_inventory(inventory, "кава", -1)
print("Склад після оновлень:", inventory)

low_stock = [product for product, qty in inventory.items() if qty < 5]
print("Продукти, яких менше ніж 5:", low_stock)