import hashlib
import hmac
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")
ITERATIONS = 200_000

def hash_password(password: str, salt: bytes = None) -> str:
    if salt is None:
        salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"

def check_password(password: str, stored: str) -> bool:
    salt_hex, _ = stored.split("$")
    new_hash = hash_password(password, bytes.fromhex(salt_hex))
    return hmac.compare_digest(new_hash, stored)

def create_table() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                login     TEXT NOT NULL UNIQUE,
                password  TEXT NOT NULL,
                full_name TEXT NOT NULL
            )
            """
        )

def add_user(login: str, password: str, full_name: str) -> bool:
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT INTO users (login, password, full_name) VALUES (?, ?, ?)",
                (login, hash_password(password), full_name),
            )
        print(f"Користувача '{login}' додано.")
        return True
    except sqlite3.IntegrityError:
        print(f"Помилка: користувач з логіном '{login}' вже існує.")
        return False

def update_password(login: str, new_password: str) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "UPDATE users SET password = ? WHERE login = ?",
            (hash_password(new_password), login),
        )
    if cursor.rowcount == 0:
        print(f"Помилка: користувача '{login}' не знайдено.")
        return False
    print(f"Пароль користувача '{login}' оновлено.")
    return True

def authenticate(login: str, password: str) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT password, full_name FROM users WHERE login = ?", (login,)
        ).fetchone()
    if row is None or not check_password(password, row[0]):
        print("Невірний логін або пароль.")
        return False
    print(f"Автентифікація успішна. Вітаємо, {row[1]}!")
    return True

def main() -> None:
    create_table()
    while True:
        print("\n1 - Додати користувача")
        print("2 - Оновити пароль")
        print("3 - Перевірити автентифікацію")
        print("0 - Вихід")
        choice = input("Ваш вибір: ").strip()

        if choice == "1":
            login = input("Логін: ").strip()
            password = input("Пароль: ")
            full_name = input("ПІБ: ").strip()
            if not login or not password or not full_name:
                print("Помилка: усі поля обов'язкові.")
            else:
                add_user(login, password, full_name)
        elif choice == "2":
            login = input("Логін: ").strip()
            new_password = input("Новий пароль: ")
            if not new_password:
                print("Помилка: пароль не може бути порожнім.")
            else:
                update_password(login, new_password)
        elif choice == "3":
            login = input("Логін: ").strip()
            password = input("Пароль: ")
            authenticate(login, password)
        elif choice == "0":
            print("До побачення!")
            break
        else:
            print("Невідомий пункт меню.")

if __name__ == "__main__":
    main()