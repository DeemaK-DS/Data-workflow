# scripts/run_day3_build_analytics.py

import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from data_workflow.config import make_paths
from data_workflow.quality import require_columns, assert_non_empty, assert_unique_key
from data_workflow.transforms import parse_datetime, add_time_parts, winsorize
from data_workflow.joins import safe_left_join


def main() -> None:
    p = make_paths(ROOT)

    orders = pd.read_parquet(p.processed / "orders_clean.parquet")
    users = pd.read_parquet(p.processed / "users.parquet")

    require_columns(orders, ["order_id", "user_id", "amount", "created_at"])
    require_columns(users, ["user_id"])

    assert_non_empty(orders, "orders")
    assert_non_empty(users, "users")
    assert_unique_key(users, "user_id")

    orders = (
        orders
        .pipe(parse_datetime, col="created_at", utc=True)
        .pipe(add_time_parts, ts_col="created_at")
    )

    joined = safe_left_join(
        orders,
        users,
        on="user_id",
        validate="many_to_one",
    )

    joined = joined.assign(
        amount_winsor=winsorize(joined["amount"]),
        amount__is_outlier=lambda d: d["amount"] != d["amount_winsor"],
    )

    joined.to_parquet(p.processed / "analytics_table.parquet", index=False)


if __name__ == "__main__":
    main()
