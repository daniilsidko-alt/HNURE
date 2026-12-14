import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "security_events.db")
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"

@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def create_tables() -> None:
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS EventSources (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                name     TEXT NOT NULL UNIQUE,
                location TEXT,
                type     TEXT
            );

            CREATE TABLE IF NOT EXISTS EventTypes (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                type_name TEXT NOT NULL UNIQUE,
                severity  TEXT
            );

            CREATE TABLE IF NOT EXISTS SecurityEvents (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp     DATETIME NOT NULL,
                source_id     INTEGER NOT NULL,
                event_type_id INTEGER NOT NULL,
                message       TEXT,
                ip_address    TEXT,
                username      TEXT,
                FOREIGN KEY (source_id)     REFERENCES EventSources (id),
                FOREIGN KEY (event_type_id) REFERENCES EventTypes (id)
            );
            """
        )

def add_event_source(name: str, location: str, source_type: str):
    try:
        with db() as conn:
            cursor = conn.execute(
                "INSERT INTO EventSources (name, location, type) VALUES (?, ?, ?)",
                (name, location, source_type),
            )
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        print(f"Помилка: джерело '{name}' вже існує.")
        return None

def add_event_type(type_name: str, severity: str):
    try:
        with db() as conn:
            cursor = conn.execute(
                "INSERT INTO EventTypes (type_name, severity) VALUES (?, ?)",
                (type_name, severity),
            )
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        print(f"Помилка: тип події '{type_name}' вже існує.")
        return None

def add_security_event(source_id: int, event_type_id: int, message: str,
                       ip_address: str = None, username: str = None,
                       timestamp: str = None):
    if timestamp is None:
        timestamp = datetime.now().strftime(TIME_FORMAT)
    try:
        with db() as conn:
            cursor = conn.execute(
                """INSERT INTO SecurityEvents
                   (timestamp, source_id, event_type_id, message, ip_address, username)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (timestamp, source_id, event_type_id, message, ip_address, username),
            )
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        print("Помилка: невірний source_id або event_type_id (порушення зовнішнього ключа).")
        return None

def get_source_id(name: str):
    with db() as conn:
        row = conn.execute("SELECT id FROM EventSources WHERE name = ?", (name,)).fetchone()
    return row["id"] if row else None

def get_event_type_id(type_name: str):
    with db() as conn:
        row = conn.execute("SELECT id FROM EventTypes WHERE type_name = ?", (type_name,)).fetchone()
    return row["id"] if row else None

EVENT_SELECT = """
    SELECT e.id, e.timestamp, s.name AS source, t.type_name, t.severity,
           e.message, e.ip_address, e.username
    FROM SecurityEvents e
    JOIN EventSources s ON s.id = e.source_id
    JOIN EventTypes   t ON t.id = e.event_type_id
"""

def _since(**delta) -> str:
    return (datetime.now() - timedelta(**delta)).strftime(TIME_FORMAT)

def get_failed_logins_last_24h() -> list:
    with db() as conn:
        return conn.execute(
            EVENT_SELECT + " WHERE t.type_name = 'Login Failed' AND e.timestamp >= ? "
                           "ORDER BY e.timestamp DESC",
            (_since(hours=24),),
        ).fetchall()

def find_brute_force_ips(max_attempts: int = 5, hours: int = 1) -> list:
    with db() as conn:
        return conn.execute(
            """SELECT e.ip_address, COUNT(*) AS attempts
               FROM SecurityEvents e
               JOIN EventTypes t ON t.id = e.event_type_id
               WHERE t.type_name = 'Login Failed'
                 AND e.ip_address IS NOT NULL
                 AND e.timestamp >= ?
               GROUP BY e.ip_address
               HAVING COUNT(*) > ?
               ORDER BY attempts DESC""",
            (_since(hours=hours), max_attempts),
        ).fetchall()

def get_critical_events_last_week_by_source() -> dict:
    with db() as conn:
        rows = conn.execute(
            EVENT_SELECT + " WHERE t.severity = 'Critical' AND e.timestamp >= ? "
                           "ORDER BY s.name, e.timestamp DESC",
            (_since(days=7),),
        ).fetchall()
    grouped = {}
    for row in rows:
        grouped.setdefault(row["source"], []).append(row)
    return grouped

def search_events_by_keyword(keyword: str) -> list:
    escaped = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    with db() as conn:
        return conn.execute(
            EVENT_SELECT + " WHERE e.message LIKE ? ESCAPE '\\' ORDER BY e.timestamp DESC",
            (f"%{escaped}%",),
        ).fetchall()

def seed_test_data() -> None:
    with db() as conn:
        if conn.execute("SELECT COUNT(*) FROM SecurityEvents").fetchone()[0] > 0:
            return

    for type_name, severity in [
        ("Login Success", "Informational"),
        ("Login Failed", "Warning"),
        ("Port Scan Detected", "Warning"),
        ("Malware Alert", "Critical"),
    ]:
        add_event_type(type_name, severity)

    add_event_source("Firewall_A", "192.168.1.1", "Firewall")
    add_event_source("Web_Server_Logs", "10.0.0.5", "Web Server")
    add_event_source("IDS_Sensor_B", "10.0.0.9", "IDS")

    fw, web, ids = (get_source_id(n) for n in ("Firewall_A", "Web_Server_Logs", "IDS_Sensor_B"))
    ok, failed, scan, malware = (
        get_event_type_id(n)
        for n in ("Login Success", "Login Failed", "Port Scan Detected", "Malware Alert")
    )

    now = datetime.now()

    def ts(**delta):
        return (now - timedelta(**delta)).strftime(TIME_FORMAT)

    events = [
        (web, ok, "User alice logged in successfully", "192.168.1.20", "alice", ts(minutes=30)),
        (web, ok, "User bob logged in successfully", "192.168.1.21", "bob", ts(hours=5)),
        *[
            (web, failed, f"Failed password for admin (attempt {i + 1})",
             "203.0.113.50", "admin", ts(minutes=5 * (i + 1)))
            for i in range(7)
        ],
        (web, failed, "Failed password for bob", "198.51.100.7", "bob", ts(minutes=12)),
        (fw, failed, "Failed password for bob", "198.51.100.7", "bob", ts(minutes=20)),
        (fw, failed, "Failed password for bob", "198.51.100.7", "bob", ts(minutes=50)),
        (web, failed, "Failed password for root", "198.51.100.8", "root", ts(hours=30)),
        (ids, scan, "Port scan detected: ports 20-1024", "203.0.113.77", None, ts(hours=2)),
        (ids, malware, "Malware signature Trojan.Generic detected", "10.0.0.45", None, ts(days=3)),
        (fw, malware, "Malware download blocked", "10.0.0.46", "carol", ts(days=1)),
        (ids, malware, "Ransomware activity detected", "10.0.0.47", None, ts(hours=6)),
        (web, malware, "Old malware alert (outside the week)", "10.0.0.48", None, ts(days=10)),
    ]
    for source_id, type_id, message, ip, user, timestamp in events:
        add_security_event(source_id, type_id, message, ip, user, timestamp)

def print_events(rows) -> None:
    if not rows:
        print("  (подій немає)")
    for r in rows:
        print(f"  [{r['timestamp']}] {r['source']:<16} {r['type_name']:<18} "
              f"ip={r['ip_address']} user={r['username']} | {r['message']}")

def main() -> None:
    create_tables()
    seed_test_data()

    print("=== Події 'Login Failed' за останні 24 години ===")
    print_events(get_failed_logins_last_24h())

    print("\n=== IP з більш ніж 5 невдалими входами за останню годину ===")
    suspicious = find_brute_force_ips()
    if not suspicious:
        print("  (підозрілих IP не виявлено)")
    for row in suspicious:
        print(f"  {row['ip_address']}: {row['attempts']} спроб")

    print("\n=== Critical-події за останній тиждень (за джерелами) ===")
    for source, events in get_critical_events_last_week_by_source().items():
        print(f" {source}:")
        print_events(events)

    keyword = "malware"
    print(f"\n=== Події, що містять '{keyword}' ===")
    print_events(search_events_by_keyword(keyword))

if __name__ == "__main__":
    main()