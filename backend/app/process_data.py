import json
import math
from pathlib import Path
from datetime import datetime, timedelta, time
from collections import defaultdict

DATA_DIR = Path(__file__).resolve().parent / "data"

# Temporary assumption: 10 AM UTC.
# Replace with the verified purchasing cutoff.
DECISION_CUTOFF = time(10, 0)


def read_file(filename):
    with open(DATA_DIR / filename, "r", encoding="utf-8") as file:
        return json.load(file)


def save_file(data, filename):
    with open(DATA_DIR / filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def parse_datetime(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def select_forecasts(forecasts):
    selected = {}

    for forecast in forecasts:
        start_time = parse_datetime(forecast["startTime"])
        publish_time = parse_datetime(forecast["publishTime"])

        decision_date = start_time.date() - timedelta(days=1)

        cutoff = datetime.combine(
            decision_date,
            DECISION_CUTOFF,
            tzinfo=start_time.tzinfo
        )

        # Ignore forecasts published after the decision.
        if publish_time > cutoff:
            continue

        # Select the latest eligible forecast.
        existing = selected.get(start_time)

        if existing is None or publish_time > parse_datetime(
            existing["publishTime"]
        ):
            selected[start_time] = forecast

    return selected


def match_datasets(generations, forecasts):
    matched = []
    actuals = {}

    # Select the latest actual record if duplicates exist.
    for generation in generations:
        start_time = parse_datetime(generation["startTime"])
        existing = actuals.get(start_time)

        if existing is None or parse_datetime(
            generation["publishTime"]
        ) > parse_datetime(existing["publishTime"]):
            actuals[start_time] = generation

    for start_time, generation in sorted(actuals.items()):
        forecast = forecasts.get(start_time)

        if forecast is None:
            continue

        actual_value = generation["generation"]
        forecast_value = forecast["generation"]

        if actual_value is None or forecast_value is None:
            continue

        matched.append({
            "startTime": generation["startTime"],
            "deliveryDate": start_time.date().isoformat(),
            "decisionDate": (
                start_time.date() - timedelta(days=1)
            ).isoformat(),
            "settlementPeriod": generation["settlementPeriod"],
            "forecastPublishTime": forecast["publishTime"],
            "actual": actual_value,
            "forecast": forecast_value
        })

    return matched


def calculate_errors(records):
    for record in records:
        error = record["forecast"] - record["actual"]

        record["error"] = error
        record["absoluteError"] = abs(error)
        record["squaredError"] = error ** 2

    return records


def calculate_metrics(records):
    n = len(records)

    if n == 0:
        return None

    bias = sum(r["error"] for r in records) / n

    mae = sum(r["absoluteError"] for r in records) / n

    mse = sum(r["squaredError"] for r in records) / n

    rmse = math.sqrt(mse)

    return {
        "averageActual": round(
            sum(r["actual"] for r in records) / n, 2
        ),
        "averageForecast": round(
            sum(r["forecast"] for r in records) / n, 2
        ),
        "bias": round(bias, 2),
        "mae": round(mae, 2),
        "mse": round(mse, 2),
        "rmse": round(rmse, 2),
        "matchedPeriods": n
    }


def calculate_daily_metrics(records):
    grouped = defaultdict(list)

    for record in records:
        date = record["deliveryDate"]
        grouped[date].append(record)

    daily_metrics = []

    for date, daily_records in sorted(grouped.items()):
        metrics = calculate_metrics(daily_records)

        daily_metrics.append({
            "deliveryDate": date,
            **metrics
        })

    return daily_metrics


def start():
    generations = read_file("generations.json")
    forecasts = read_file("forecasts.json")

    selected_forecasts = select_forecasts(forecasts)

    matched_records = match_datasets(
        generations,
        selected_forecasts
    )

    processed_records = calculate_errors(matched_records)

    summary = {
        "monthly": calculate_metrics(processed_records),
        "daily": calculate_daily_metrics(processed_records),
        "expectedPeriods": 1488,
        "matchedPeriods": len(processed_records)
    }

    save_file(processed_records, "processed.json")
    save_file(summary, "summary.json")

    print("Processing completed")
    print(f"Actual records: {len(generations)}")
    print(f"Forecast records: {len(forecasts)}")
    print(f"Matched records: {len(processed_records)}")
    print("Monthly metrics:", summary["monthly"])


if __name__ == "__main__":
    start()