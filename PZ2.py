import hashlib
import hmac
import os
from datetime import datetime

ITERATIONS = 100_000

def hash_password(password: str, salt: bytes = None) -> str:
    if salt is None:
        salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"

class User:

    role = "user"

    def __init__(self, username: str, password: str, is_active: bool = True):
        self.username = username
        self.password_hash = hash_password(password)
        self.is_active = is_active

    def verify_password(self, password: str) -> bool:
        salt_hex, _ = self.password_hash.split("$")
        candidate = hash_password(password, bytes.fromhex(salt_hex))
        return hmac.compare_digest(candidate, self.password_hash)

    def has_permission(self, action: str) -> bool:
        return False

    def on_login(self) -> None:
        pass
    def __repr__(self) -> str:
        status = "активний" if self.is_active else "неактивний"
        return f"{self.__class__.__name__}(username='{self.username}', {status})"

class Administrator(User):

    role = "admin"

    def __init__(self, username: str, password: str, is_active: bool = True,
                 permissions: list = None):
        super().__init__(username, password, is_active)
        self.permissions = set(permissions) if permissions else {"read", "write", "delete", "manage_users"}

    def add_permission(self, permission: str) -> None:
        self.permissions.add(permission)

    def remove_permission(self, permission: str) -> None:
        self.permissions.discard(permission)

    def has_permission(self, action: str) -> bool:
        return action in self.permissions

    def deactivate_user(self, user: User) -> None:
        if not self.has_permission("manage_users"):
            raise PermissionError(f"'{self.username}' не має права керувати користувачами.")
        user.is_active = False

    def activate_user(self, user: User) -> None:
        if not self.has_permission("manage_users"):
            raise PermissionError(f"'{self.username}' не має права керувати користувачами.")
        user.is_active = True

class RegularUser(User):

    role = "regular"

    def __init__(self, username: str, password: str, is_active: bool = True):
        super().__init__(username, password, is_active)
        self.last_login = None

    def has_permission(self, action: str) -> bool:
        return action in {"read", "write"}

    def on_login(self) -> None:
        self.last_login = datetime.now()

class GuestUser(User):

    role = "guest"

    def has_permission(self, action: str) -> bool:
        return action == "read"

class AccessControl:
    def __init__(self):
        self.users = {}

    def add_user(self, user: User) -> None:
        if not isinstance(user, User):
            raise TypeError("Можна додавати лише об'єкти класу User та його підкласів.")
        if user.username in self.users:
            raise ValueError(f"Користувач '{user.username}' вже існує.")
        self.users[user.username] = user

    def authenticate_user(self, username: str, password: str):
        user = self.users.get(username)
        if user is None or not user.is_active:
            return None
        if not user.verify_password(password):
            return None
        user.on_login()
        return user

def main() -> None:
    system = AccessControl()

    admin = Administrator("admin", "admin123")
    alice = RegularUser("alice", "alice_pw")
    guest = GuestUser("guest", "guest_pw")
    bob = RegularUser("bob", "bob_pw", is_active=False)

    for user in (admin, alice, guest, bob):
        system.add_user(user)
    print("Користувачі в системі:", list(system.users.values()))

    try:
        system.add_user(RegularUser("alice", "other"))
    except ValueError as error:
        print("Помилка додавання:", error)

    print("\n--- Автентифікація ---")
    attempts = [
        ("admin", "admin123"),
        ("alice", "alice_pw"),
        ("alice", "wrong"),
        ("ghost", "pw"),
        ("bob", "bob_pw"),
    ]
    for username, password in attempts:
        result = system.authenticate_user(username, password)
        print(f"{username:<6} -> {result if result else 'відмовлено'}")

    print("\n--- Права доступу ---")
    for user in (admin, alice, guest):
        rights = [a for a in ("read", "write", "delete") if user.has_permission(a)]
        print(f"{user.username:<6} ({user.role}): {rights}")

    print("\nОстання дата входу alice:", alice.last_login)

    print("\n--- Адміністратор блокує користувача ---")
    admin.deactivate_user(alice)
    print("alice після блокування:", system.authenticate_user("alice", "alice_pw"))
    admin.activate_user(alice)
    print("alice після розблокування:", system.authenticate_user("alice", "alice_pw"))

if __name__ == "__main__":
    main()