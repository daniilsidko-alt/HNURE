import os
import sys
from datetime import date, datetime, timedelta

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import requests

API_URL = "https://bank.gov.ua/NBU_Exchange/exchange_site"

CURRENCIES = ["USD", "EUR"]
DAYS = 90
OUTPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exchange_rates.png")

def fetch_rates(currency: str, start: date, end: date) -> list:

    url = (
        f"{API_URL}?start={start:%Y%m%d}&end={end:%Y%m%d}"
        f"&valcode={currency.lower()}&sort=exchangedate&order=asc&json"
    )
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    if not data:
        raise ValueError(f"API не повернуло даних для валюти {currency}.")

    return [
        (datetime.strptime(item["exchangedate"], "%d.%m.%Y"), item["rate_per_unit"])
        for item in data
    ]

def plot_rates(rates_by_currency: dict, days: int) -> None:
    fig, ax = plt.subplots(figsize=(11, 6))

    for currency, rates in rates_by_currency.items():
        dates = [d for d, _ in rates]
        values = [r for _, r in rates]
        ax.plot(dates, values, linewidth=2, label=currency)

    ax.set_title(f"Офіційний курс гривні (НБУ) за останні {days} днів")
    ax.set_xlabel("Дата")
    ax.set_ylabel("Курс, грн за 1 одиницю валюти")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m.%Y"))
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()

    fig.savefig(OUTPUT_FILE, dpi=150)
    print(f"Графік збережено: {OUTPUT_FILE}")
    plt.show()

def main() -> None:
    end = date.today()
    start = end - timedelta(days=DAYS)

    rates_by_currency = {}
    for currency in CURRENCIES:
        try:
            rates_by_currency[currency] = fetch_rates(currency, start, end)
            print(f"{currency}: отримано {len(rates_by_currency[currency])} значень")
        except requests.exceptions.ConnectionError:
            print(f"{currency}: немає з'єднання з інтернетом або API недоступне.")
        except requests.exceptions.Timeout:
            print(f"{currency}: сервер не відповів вчасно.")
        except requests.exceptions.HTTPError as error:
            print(f"{currency}: помилка HTTP: {error}")
        except (ValueError, KeyError) as error:
            print(f"{currency}: не вдалося обробити відповідь API: {error}")

    if not rates_by_currency:
        print("Немає даних для побудови графіка.")
        sys.exit(1)

    plot_rates(rates_by_currency, DAYS)

if __name__ == "__main__":
    main()