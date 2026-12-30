# EEG CSV Validator CLI

A Python command-line quality-control tool for validating raw timestamped EEG sensor logs (`time_ms,voltage`) before downstream signal processing. It separates valid readings from malformed rows, records explicit rejection reasons, exports a structured JSON summary, and verifies its rules with automated `pytest` unit tests.

## Why This Exists
In a brain-computer interface (BCI) or biosignal pipeline, downstream filters and models assume clean inputs. This tool acts as an upfront data-integrity gate—catching missing headers, blank cells, non-numeric text, negative timestamps, and out-of-range spikes before signal analysis runs.

## Validation Rules
- **Header check:** Requires `time_ms` and `voltage` columns; raises a `ValueError` if missing.
- **Missing values (`missing_value`):** Rejects rows with blank timestamps or voltages.
- **Type checks (`non_numeric`):** Rejects entries that cannot be parsed as floats (e.g., sensor error strings).
- **Timestamp sanity (`negative_time`):** Rejects negative `time_ms` values.
- **Bounds check (`out_of_range`):** Rejects voltages outside `[--min-v, --max-v]`.

## How to Run
```bash
python validator.py sample_data/messy_eeg.csv
