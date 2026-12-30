from pathlib import Path
import pytest
from validator import validate_csv


def test_validates_mixed_rows(tmp_path: Path) -> None:
    raw = tmp_path / "raw.csv"
    raw.write_text(
        "time_ms,voltage\n"
        "0,1.5\n"
        "4,BAD\n"
        "8,\n"
        "12,500.0\n"
        "-1,0.5\n"
        "16,-2.0\n",
        encoding="utf-8",
    )

    summary = validate_csv(
        input_path=raw,
        clean_out=tmp_path / "clean.csv",
        rejected_out=tmp_path / "rejected.csv",
        summary_out=tmp_path / "summary.json",
    )

    assert summary["total_rows"] == 6
    assert summary["clean_rows"] == 2
    assert summary["rejected_rows"] == 4
    assert summary["reason_counts"] == {
        "non_numeric": 1,
        "missing_value": 1,
        "out_of_range": 1,
        "negative_time": 1,
    }


def test_rejects_missing_headers(tmp_path: Path) -> None:
    bad = tmp_path / "bad.csv"
    bad.write_text("timestamp,val\n0,1.0\n", encoding="utf-8")

    with pytest.raises(ValueError, match="CSV must contain headers"):
        validate_csv(
            input_path=bad,
            clean_out=tmp_path / "clean.csv",
            rejected_out=tmp_path / "rejected.csv",
            summary_out=tmp_path / "summary.json",
        )
