import csv
from pathlib import Path

TITLE = "우리 공장 온도 관제판"
THRESHOLD = 58
FOLDER = Path(__file__).resolve().parent


def load_records():
    with (FOLDER / "sensor_log.csv").open(encoding="utf-8-sig", newline="") as file:
        return [(row["시간"], float(row["온도"])) for row in csv.DictReader(file)]


def summary(records):
    highest = max(records, key=lambda row: row[1]) if records else None
    return [
        ("기록 수", f"{len(records)}개"),
        ("평균 온도", f"{sum(t for _, t in records) / len(records):.1f}도" if records else "없음"),
        ("최고 온도", f"{highest[0]} {highest[1]:.1f}도" if highest else "없음"),
        ("경보 수", f"{sum(t > THRESHOLD for _, t in records)}회"),
    ]


def show_bars(records):
    print("\n온도 상황판")
    for time, temperature in sorted(records, key=lambda row: row[0]):
        bar = "■" * max(0, int(temperature - 45))
        alert = " 경보" if temperature > THRESHOLD else ""
        print(f"{time} {temperature:.1f}도 {bar}{alert}".rstrip())


def main():
    records = load_records()
    print(TITLE)
    for label, value in summary(records):
        print(f"{label}: {value}")
    show_bars(records)


if __name__ == "__main__":
    main()
