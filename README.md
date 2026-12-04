# Freight Parquet Partitioning Benchmark

Generate 600,000 deterministic freight records across 30 dates. Write a flat Parquet file and a Hive-style date-partitioned dataset. Run the same one-day aggregation on both and verify identical count and weight.

Use Python 3.12 or later. In an active virtual environment, run:

```sh
python -m pip install -r requirements.txt
python demo.py
```

The script warms each layout once, alternates execution order over eight trials, and reports median wall time with a terminal bar chart. It uses one DuckDB thread, local temporary files, and the normal OS cache. It excludes generation and writing time. Expected counts and sums are 20,000 and 1,019,942.

See [one observed run](example-output.txt). Timing reflects this dataset, query, and environment.
