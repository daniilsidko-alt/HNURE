import sqlite3
import pytest
import LB3


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(LB3, "DB_PATH", str(tmp_path / "test_users.db"))
    monkeypatch.setattr(LB3, "ITERATIONS", 1000)  # швидше для тестів
    LB3.create_table()
    return LB3.DB_PATH

def get_user(db_path, login):
    with sqlite3.connect(db_path) as conn:
        return conn.execute(
            "SELECT login, password, full_name FROM users WHERE login = ?", (login,)
        ).fetchone()

def run_main(monkeypatch, inputs):
    answers = iter(inputs)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    LB3.main()

def test_hash_password_format(monkeypatch):
    monkeypatch.setattr(LB3, "ITERATIONS", 1000)
    result = LB3.hash_password("secret")
    salt, digest = result.split("$")
    assert len(bytes.fromhex(salt)) == 16
    assert len(bytes.fromhex(digest)) == 32
    assert "secret" not in result

def test_hash_password_random_salt(monkeypatch):
    monkeypatch.setattr(LB3, "ITERATIONS", 1000)
    assert LB3.hash_password("secret") != LB3.hash_password("secret")

def test_hash_password_same_salt_is_deterministic(monkeypatch):
    monkeypatch.setattr(LB3, "ITERATIONS", 1000)
    salt = b"0123456789abcdef"
    assert LB3.hash_password("pw", salt) == LB3.hash_password("pw", salt)

def test_check_password_correct(monkeypatch):
    monkeypatch.setattr(LB3, "ITERATIONS", 1000)
    stored = LB3.hash_password("secret")
    assert LB3.check_password("secret", stored) is True

def test_check_password_wrong(monkeypatch):
    monkeypatch.setattr(LB3, "ITERATIONS", 1000)
    stored = LB3.hash_password("secret")
    assert LB3.check_password("Secret", stored) is False
    assert LB3.check_password("", stored) is False

def test_create_table_has_required_columns(db):
    with sqlite3.connect(db) as conn:
        columns = [row[1] for row in conn.execute("PRAGMA table_info(users)")]
    assert {"login", "password", "full_name"} <= set(columns)

def test_create_table_is_idempotent(db):
    LB3.add_user("ivan", "pw", "Іваненко Іван")
    LB3.create_table()
    assert get_user(db, "ivan") is not None

def test_add_user_success_stores_hash(db):
    assert LB3.add_user("ivan", "pw123", "Іваненко Іван Іванович") is True
    login, stored_password, full_name = get_user(db, "ivan")
    assert login == "ivan"
    assert full_name == "Іваненко Іван Іванович"
    assert stored_password != "pw123"
    assert LB3.check_password("pw123", stored_password)

def test_add_user_duplicate_login(db, capsys):
    assert LB3.add_user("ivan", "pw1", "Перший") is True
    assert LB3.add_user("ivan", "pw2", "Другий") is False
    assert "вже існує" in capsys.readouterr().out
    assert get_user(db, "ivan")[2] == "Перший"

def test_update_password_success(db):
    LB3.add_user("ivan", "old", "Іваненко Іван")
    assert LB3.update_password("ivan", "new") is True
    stored = get_user(db, "ivan")[1]
    assert LB3.check_password("new", stored)
    assert not LB3.check_password("old", stored)

def test_update_password_unknown_user(db, capsys):
    assert LB3.update_password("ghost", "pw") is False
    assert "не знайдено" in capsys.readouterr().out
    assert get_user(db, "ghost") is None

def test_authenticate_success(db, capsys):
    LB3.add_user("ivan", "pw", "Іваненко Іван")
    assert LB3.authenticate("ivan", "pw") is True
    assert "Іваненко Іван" in capsys.readouterr().out

def test_authenticate_wrong_password(db, capsys):
    LB3.add_user("ivan", "pw", "Іваненко Іван")
    assert LB3.authenticate("ivan", "wrong") is False
    assert "Невірний логін або пароль" in capsys.readouterr().out

def test_authenticate_unknown_user(db, capsys):
    assert LB3.authenticate("ghost", "pw") is False
    assert "Невірний логін або пароль" in capsys.readouterr().out

def test_main_add_and_authenticate(db, monkeypatch, capsys):
    run_main(monkeypatch, ["1", "anna", "pass1", "Коваль Анна", "3", "anna", "pass1", "0"])
    out = capsys.readouterr().out
    assert get_user(db, "anna") is not None
    assert "Автентифікація успішна" in out
    assert "До побачення" in out

def test_main_add_with_empty_fields(db, monkeypatch, capsys):
    run_main(monkeypatch, ["1", "", "", "", "0"])
    assert "усі поля обов'язкові" in capsys.readouterr().out
    assert get_user(db, "") is None

def test_main_update_password_flow(db, monkeypatch, capsys):
    run_main(
        monkeypatch,
        ["1", "bob", "old", "Бондар Богдан",
         "2", "bob", "",
         "2", "bob", "new",
         "3", "bob", "new",
         "0"],
    )
    out = capsys.readouterr().out
    assert "пароль не може бути порожнім" in out
    assert "оновлено" in out
    assert "Автентифікація успішна" in out

def test_main_unknown_menu_item(db, monkeypatch, capsys):
    run_main(monkeypatch, ["9", "0"])
    assert "Невідомий пункт меню" in capsys.readouterr().out