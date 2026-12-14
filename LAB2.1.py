import os
import re

STATUS_PATTERN = re.compile(r'^\S+ \S+ \S+ \[[^\]]+\] "[^"]*" (\d{3}) ')

def analyze_log_file(log_file_path: str) -> dict:
    status_counts = {}
    try:
        with open(log_file_path, "r", encoding="utf-8", errors="replace") as file:
            for line in file:
                match = STATUS_PATTERN.match(line)
                if match:
                    code = match.group(1)
                    status_counts[code] = status_counts.get(code, 0) + 1
    except FileNotFoundError:
        print(f"Помилка: файл '{log_file_path}' не знайдено.")
    except IOError as error:
        print(f"Помилка читання файлу '{log_file_path}': {error}")
    return status_counts

if __name__ == "__main__":
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apache_logs.txt")
    result = analyze_log_file(path)

    print("Кількість входжень кодів відповіді:")
    for code, count in sorted(result.items()):
        print(f"{code}: {count}")