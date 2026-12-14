import hashlib
import os

def generate_file_hashes(*file_paths) -> dict:
    hashes = {}
    for path in file_paths:
        try:
            sha256 = hashlib.sha256()
            with open(path, "rb") as file:
                for chunk in iter(lambda: file.read(4096), b""):
                    sha256.update(chunk)
            hashes[path] = sha256.hexdigest()
        except FileNotFoundError:
            print(f"Помилка: файл '{path}' не знайдено.")
        except IOError as error:
            print(f"Помилка читання файлу '{path}': {error}")
    return hashes

if __name__ == "__main__":
    folder = os.path.dirname(os.path.abspath(__file__))
    files = [
        os.path.abspath(__file__),
        os.path.join(folder, "apache_logs.txt"),
        os.path.join(folder, "no_such_file.txt"),
    ]

    result = generate_file_hashes(*files)
    for file_path, file_hash in result.items():
        print(f"{file_path}\n  SHA-256: {file_hash}")