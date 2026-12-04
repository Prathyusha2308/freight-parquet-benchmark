"""Compare two Parquet layouts with an identical selective query."""
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
import platform
import duckdb

with TemporaryDirectory() as temp, duckdb.connect(config={'threads': 1}) as db:
    root = Path(temp).as_posix().replace("'", "''")
    db.execute("""create table freight as select i as id,
        date '2026-01-01' + (i % 30)::integer as ship_day,
        1 + (i % 101) as weight from range(600000) t(i)""")
    db.execute(f"copy freight to '{root}/flat.parquet' (format parquet)")
    db.execute(f"copy freight to '{root}/by_day' (format parquet, partition_by(ship_day))")
    paths = {'Flat': f'{root}/flat.parquet', 'Partitioned': f'{root}/by_day/*/*.parquet'}
    def query(path):
        return db.execute("""select count(*), sum(weight)
            from read_parquet(?, hive_partitioning=true)
            where ship_day = date '2026-01-07'""", [path]).fetchone()
    outputs = [query(path) for path in paths.values()]
    assert outputs[0] == outputs[1] and outputs[0][0] == 20000, outputs
    timings = {label: [] for label in paths}
    for trial in range(8):
        order = list(paths) if trial % 2 == 0 else list(reversed(paths))
        for label in order:
            start = perf_counter()
            query(paths[label])
            timings[label].append((perf_counter() - start) * 1000)
    medians = {label: median(ms) for label, ms in timings.items()}
    print(f'DuckDB {duckdb.__version__} | {platform.system()} {platform.machine()} | 1 thread')
    print(f'Identical result (count, weight): {outputs[0]}')
    for label, ms in medians.items():
        print(f'{label:12} {ms:6.2f} ms {"█" * max(1, round(30 * ms / max(medians.values())))}')
