"""Download and normalize the public-domain Pune daily temperature dataset.

Source: OpenCity resource attributed to the India Meteorological Department (IMD).
The source contains daily date, rainfall, maximum temperature and minimum
temperature. The controller uses the daily midpoint (Tmax + Tmin) / 2 as an
outdoor-air temperature test input; it is not an indoor sensor measurement.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "data" / "pune_daily_temperature_imd.csv"

SOURCE_URL = (
    "https://newdata.opencity.in/dataset/e57cd149-fd78-4853-80b8-47d3d082845e/"
    "resource/7a654494-2597-4405-8eb4-f0db760f1c1b/download/"
    "291ea394-8201-4064-8b8b-9de612edb1c0.csv"
)

OUTPUT_FIELDS = [
    "sample_id",
    "timestamp",
    "setpoint_c",
    "measured_temperature_c",
    "temp_min_c",
    "temp_max_c",
    "rain_mm",
]


def normalize_header(value: str) -> str:
    """Make source headers comparable despite spaces, punctuation and case."""
    return re.sub(r"[^a-z0-9]", "", (value or "").strip().lower())


def parse_number(value: Optional[str]) -> Optional[float]:
    """Parse a numeric source cell, returning None for common missing markers."""
    if value is None:
        return None
    text = value.strip()
    if not text or text.lower() in {"na", "n/a", "nan", "null", "-", "--"}:
        return None
    try:
        number = float(text)
    except ValueError:
        return None
    if number != number or number in {-999.0, -9999.0, 9999.0}:
        return None
    return number


def parse_date(value: str) -> str:
    """Return source date as ISO YYYY-MM-DD."""
    text = (value or "").strip()
    formats = (
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y/%m/%d",
        "%d-%b-%Y",
        "%d %b %Y",
    )
    for date_format in formats:
        try:
            return datetime.strptime(text, date_format).date().isoformat()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).date().isoformat()
    except ValueError as exc:
        raise ValueError(f"Unsupported date value: {value!r}") from exc


def _first_value(row: Dict[str, str], *candidates: str) -> Optional[str]:
    """Return the first populated value among normalized source column names."""
    for candidate in candidates:
        value = row.get(candidate)
        if value is not None and value.strip():
            return value
    return None


def normalize_imd_rows(
    rows: Iterable[Dict[str, str]], setpoint_c: float
) -> List[Dict[str, object]]:
    """Convert IMD Tmax/Tmin records to the controller's canonical input schema."""
    normalized: List[Dict[str, object]] = []
    skipped = 0

    for row_number, row in enumerate(rows, start=2):
        by_header = {normalize_header(key): value for key, value in row.items() if key}
        date_value = _first_value(by_header, "date", "datetime")
        temp_max = parse_number(
            _first_value(by_header, "tempmax", "tempmaxc", "maximumtemperature", "maxtemperature")
        )
        temp_min = parse_number(
            _first_value(by_header, "tempmin", "tempm inc", "tempminc", "minimumtemperature", "mintemperature")
        )
        if not date_value or temp_max is None or temp_min is None:
            skipped += 1
            continue
        if not -90 <= temp_min <= 65 or not -90 <= temp_max <= 65:
            skipped += 1
            continue
        if temp_min > temp_max:
            raise ValueError(
                f"Minimum temperature exceeds maximum on source CSV line {row_number}"
            )

        date_iso = parse_date(date_value)
        rain = parse_number(_first_value(by_header, "rain", "rainmm", "rainfall"))
        daily_mean = (temp_max + temp_min) / 2.0
        normalized.append(
            {
                "sample_id": len(normalized) + 1,
                "timestamp": date_iso,
                "setpoint_c": round(float(setpoint_c), 2),
                "measured_temperature_c": round(daily_mean, 2),
                "temp_min_c": round(temp_min, 2),
                "temp_max_c": round(temp_max, 2),
                "rain_mm": "" if rain is None else round(rain, 2),
            }
        )

    if not normalized:
        raise ValueError(
            "No valid records found. Expected source columns Date, Temp Max and Temp Min."
        )
    if skipped:
        print(f"Skipped {skipped} source row(s) with missing or implausible values.")
    return normalized


def download_source(url: str = SOURCE_URL, timeout: int = 60) -> str:
    request = Request(
        url,
        headers={"User-Agent": "fuzzy-temperature-controller/1.0 (educational project)"},
    )
    with urlopen(request, timeout=timeout) as response:
        payload = response.read()
    return payload.decode("utf-8-sig")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download and prepare the public-domain Pune IMD temperature dataset."
    )
    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT),
        help=f"Normalized output CSV (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--setpoint-c",
        type=float,
        default=24.0,
        help="Assumed controller setpoint in °C (default: 24)",
    )
    parser.add_argument("--source-url", default=SOURCE_URL, help=argparse.SUPPRESS)
    args = parser.parse_args()

    try:
        csv_text = download_source(args.source_url)
        reader = csv.DictReader(io.StringIO(csv_text))
        if reader.fieldnames is None:
            raise ValueError("The downloaded source file is empty or is not a CSV.")
        records = normalize_imd_rows(reader, args.setpoint_c)

        output_path = Path(args.output).expanduser().resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", newline="", encoding="utf-8") as target:
            writer = csv.DictWriter(target, fieldnames=OUTPUT_FIELDS)
            writer.writeheader()
            writer.writerows(records)

        dates = [str(record["timestamp"]) for record in records]
        temps = [float(record["measured_temperature_c"]) for record in records]
        print("Pune IMD daily temperature dataset prepared successfully.")
        print(f"Rows written: {len(records)}")
        print(f"Date range: {min(dates)} to {max(dates)}")
        print(f"Daily mean temperature range: {min(temps):.2f}°C to {max(temps):.2f}°C")
        print(f"Assumed controller setpoint: {args.setpoint_c:.2f}°C")
        print(f"Output: {output_path}")
        print("Note: daily mean is the midpoint of observed Tmax and Tmin.")
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Dataset download/preparation failed: {exc}", file=sys.stderr)
        print("Check your internet connection and the source URL, then retry.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
