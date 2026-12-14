import os

def filter_ips(input_file_path: str, output_file_path: str, allowed_ips: list) -> None:
    allowed = set(allowed_ips)
    counts = {}

    try:
        with open(input_file_path, "r", encoding="utf-8", errors="replace") as file:
            for line in file:
                parts = line.split()
                if not parts:
                    continue
                ip = parts[0]
                if ip in allowed:
                    counts[ip] = counts.get(ip, 0) + 1
    except FileNotFoundError:
        print(f"Помилка - вхідний файл '{input_file_path}' не знайдено.")
        return
    except IOError as error:
        print(f"Помилка читання файлу '{input_file_path}': {error}")
        return

    try:
        with open(output_file_path, "w", encoding="utf-8") as file:
            for ip, count in counts.items():
                file.write(f"{ip} - {count}\n")
        print(f"Результат записано у '{output_file_path}'.")
    except IOError as error:
        print(f"Помилка запису у файл '{output_file_path}': {error}")

if __name__ == "__main__":
    folder = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(folder, "apache_logs.txt")
    output_path = os.path.join(folder, "allowed_ips_result.txt")

    allowed_ips = ["83.149.9.216", "24.236.252.67", "93.114.45.13", "66.249.73.135"]

    filter_ips(input_path, output_path, allowed_ips)