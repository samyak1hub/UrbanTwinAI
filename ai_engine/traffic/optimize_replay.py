from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]

REPLAY = ROOT / "models/traffic/replay"

print("=" * 65)
print("URBANTWINAI - REPLAY STORAGE OPTIMIZATION")
print("=" * 65)

total_before = 0
total_after = 0

for path in sorted(REPLAY.glob("*.parquet")):

    before = path.stat().st_size

    df = pd.read_parquet(path)

    original_rows = len(df)

    temp = path.with_suffix(".parquet.tmp")

    schema = pa.Table.from_pandas(
        df,
        preserve_index=False
    ).schema

    with pq.ParquetWriter(
        temp,
        schema,
        compression="zstd"
    ) as writer:

        for minute, group in df.groupby(
            "minute",
            sort=True
        ):

            table = pa.Table.from_pandas(
                group,
                schema=schema,
                preserve_index=False
            )

            writer.write_table(table)

    optimized = pq.ParquetFile(temp)

    if not (optimized.metadata.num_rows == original_rows):
        raise ValueError('Data integrity check failed: optimize_replay.py, original line 54')

    if not (optimized.metadata.num_row_groups == df['minute'].nunique()):
        raise ValueError('Data integrity check failed: optimize_replay.py, original line 56')

    restored = pd.read_parquet(temp)

    expected = df.sort_values(
        "minute",
        kind="stable"
    ).reset_index(drop=True)

    pd.testing.assert_frame_equal(
        expected,
        restored,
        check_dtype=True
    )

    path_index = optimized.schema.names.index("minute")

    for i in range(optimized.metadata.num_row_groups):

        stats = (
            optimized.metadata
            .row_group(i)
            .column(path_index)
            .statistics
        )

        if not (stats is not None):
            raise ValueError('Data integrity check failed: optimize_replay.py, original line 85')
        if not (stats.min == stats.max):
            raise ValueError('Data integrity check failed: optimize_replay.py, original line 86')

    del optimized

    temp.replace(path)

    after = path.stat().st_size

    total_before += before
    total_after += after

    print(f"\nScenario: {path.stem}")
    print("Records:", original_rows)
    print("Row groups:", df["minute"].nunique())
    print(f"Before: {before / 1024**2:.2f} MiB")
    print(f"After: {after / 1024**2:.2f} MiB")
    print("Data equivalence: PASSED")

print("\n===== OPTIMIZATION SUMMARY =====")

print(f"Original size: {total_before / 1024**2:.2f} MiB")
print(f"Optimized size: {total_after / 1024**2:.2f} MiB")

print("\nALL REPLAY FILES OPTIMIZED")
