import requests
import json
from pathlib import Path

BASE_URL = "https://data.elexon.co.uk/bmrs/api/v1"

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def save_to_file(data, filename):
    file_path = DATA_DIR / filename

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    print(f"Saved {len(data)} records to {filename}")


def get_generations():
    url = f"{BASE_URL}/datasets/FUELHH/stream"

    params = {
        "settlementDateFrom": "2026-01-02",
        "settlementDateTo": "2026-02-01",
        "fuelType": "WIND"
    }

    response = requests.get(url, params=params, timeout=120)
    response.raise_for_status()

    data = response.json()

    save_to_file(data, "generations.json")

    return data


def get_forecasts():
    url = f"{BASE_URL}/datasets/WINDFOR/stream"

    params = {
        "publishDateTimeFrom": "2025-12-31T00:00:00Z",
        "publishDateTimeTo": "2026-02-01T00:00:00Z"
    }

    response = requests.get(url, params=params, timeout=120)
    response.raise_for_status()

    data = response.json()

    save_to_file(data, "forecasts.json")

    return data


def start():
    get_generations()
    get_forecasts()


if __name__ == "__main__":
    start()