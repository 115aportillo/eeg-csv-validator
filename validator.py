import argparse
import csv
import json
from pathlib import Path


def validate_csv(
    input_path: Path,
    clean_out: Path,
    rejected_out: Path,
    summary_out: Path,
    min_v: float = -100.0,
    max_v: float = 100.0,
) -> dict:
    """Validate timestamped EEG CSV rows and write clean, rejected, and summary files."""
    clean_rows = []
    rejected_rows = []
    reason_counts: dict[str, int] = {}

    def reject(row_num: int, raw: dict, reason: str) -> None:
        rejected_rows.append(
            {
                "row_num": row_num,
                "time_ms": raw.get("time_ms", ""),
                "voltage": raw.get("voltage", ""),
                "reason": reason,
            }
        )
        reason_counts[reason] = reason_counts.get(reason, 0) + 1

    with input_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required_cols = {"time_ms", "voltage"}
        if not reader.fieldnames or not required_cols.issubset(reader.fieldnames):
            raise ValueError(f"CSV must contain headers: {sorted(required_cols)}")

        for idx, row in enumerate(reader, start=2):  # Row 1 is the header
            raw_t = (row.get("time_ms") or "").strip()
            raw_v = (row.get("voltage") or "").strip()

            if not raw_t or not raw_v:
                reject(idx, row, "missing_value")
                continue

            try:
                t = float(raw_t)
                v = float(raw_v)
            except ValueError:
                reject(idx, row, "non_numeric")
                continue

            if t < 0:
                reject(idx, row, "negative_time")
                continue

            if not (min_v <= v <= max_v):
                reject(idx, row, "out_of_range")
                continue

            clean_rows.append({"time_ms": t, "voltage": v})

    # Write clean CSV
    clean_out.parent.mkdir(parents=True, exist_ok=True)
    with clean_out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["time_ms", "voltage"])
        writer.writeheader()
        writer.writerows(clean_rows)

    # Write rejected CSV
    rejected_out.parent.mkdir(parents=True, exist_ok=True)
    with rejected_out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["row_num", "time_ms", "voltage", "reason"])
        writer.writeheader()
        writer.writerows(rejected_rows)

    summary = {
        "input_file": str(input_path),
        "total_rows": len(clean_rows) + len(rejected_rows),
        "clean_rows": len(clean_rows),
        "rejected_rows": len(rejected_rows),
        "reason_counts": reason_counts,
    }

    summary_out.parent.mkdir(parents=True, exist_ok=True)
    with summary_out.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate EEG CSV sensor logs.")
    parser.add_argument("input", type=Path, help="Path to raw input CSV")
    parser.add_argument("--clean-out", type=Path, default=Path("outputs/clean.csv"))
    parser.add_argument("--rejected-out", type=Path, default=Path("outputs/rejected.csv"))
    parser.add_argument("--summary-out", type=Path, default=Path("outputs/summary.json"))
    parser.add_argument("--min-v", type=float, default=-100.0)
    parser.add_argument("--max-v", type=float, default=100.0)
    args = parser.parse_args()

    summary = validate_csv(
        input_path=args.input,
        clean_out=args.clean_out,
        rejected_out=args.rejected_out,
        summary_out=args.summary_out,
        min_v=args.min_v,
        max_v=args.max_v,
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
