# validate

- `validate_extension.py`: recomputes every delta, interval and class from the raw rows without importing the producer code, and runs 8 corruption tests. Usage: `validate_extension.py <intervals.json> <output.json>`.
- `compare_rerun.py`: compares the clean rerun output field by field with the first run (`results/rerun.json`).
