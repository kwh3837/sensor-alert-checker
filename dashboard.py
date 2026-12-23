import csv
from html import escape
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


def write_report(records):
    cards = "".join(
        f'<article><h3>{escape(label)}</h3><strong>{escape(value)}</strong></article>'
        for label, value in summary(records)
    )
    bars = []
    rows = []
    scale = max([THRESHOLD] + [t for _, t in records])
    for time, temperature in sorted(records, key=lambda row: row[0]):
        time = escape(time)
        alert = temperature > THRESHOLD
        color = "alert" if alert else "normal"
        width = max(0, temperature) / scale * 100
        status = "경보" if alert else "정상"
        bars.append(
            f'<div class="chart-row"><span>{time}</span>'
            f'<div class="track"><div class="bar {color}" style="width:{width:.2f}%"></div></div>'
            f'<span>{temperature:.1f}도 {status}</span></div>'
        )
        rows.append(f'<tr><td>{time}</td><td>{temperature:.1f}도</td><td>{status}</td></tr>')
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<style>
* {{ box-sizing: border-box; }}
body {{ font-family: system-ui, sans-serif; background: #eff6ff; color: #17365d; margin: 0; }}
main {{ max-width: 960px; margin: auto; padding: 24px; }}
h1, h2 {{ color: #174ea6; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; }}
article, section {{ background: white; border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
article h3 {{ margin: 0 0 8px; font-size: 1rem; }}
article strong {{ font-size: 1.25rem; }}
.chart-row {{ display: grid; grid-template-columns: 60px 1fr 120px; align-items: center; gap: 8px; margin: 10px 0; }}
.track {{ background: #e2e8f0; border-radius: 4px; }}
.bar {{ height: 22px; border-radius: 4px; }}
.normal {{ background: #2563eb; }}
.alert {{ background: #dc2626; }}
table {{ width: 100%; border-collapse: collapse; text-align: left; }}
th, td {{ padding: 10px; border-bottom: 1px solid #dbeafe; }}
th {{ background: #dbeafe; }}
</style>
</head>
<body><main>
<h1>{TITLE}</h1>
<div class="cards">{cards}</div>
<section><h2>온도 막대 그래프</h2><p>기준값: {THRESHOLD}도 (빨간색: 경보)</p>{"".join(bars)}</section>
<section><h2>전체 기록</h2><table><thead><tr><th>시간</th><th>온도</th><th>상태</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></section>
</main></body></html>"""
    (FOLDER / "report.html").write_text(html, encoding="utf-8")


def main():
    records = load_records()
    print(TITLE)
    for label, value in summary(records):
        print(f"{label}: {value}")
    show_bars(records)
    write_report(records)


if __name__ == "__main__":
    main()
