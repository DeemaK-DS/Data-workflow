import json
import logging
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from data_workflow.io import read_orders_csv, read_users_csv, write_parquet
from data_workflow.joins import safe_left_join
from data_workflow.quality import ( require_columns,assert_non_empty,assert_unique_key,)
from data_workflow.transforms import ( enforce_schema,normalize_text,apply_mapping,
    add_missing_flags,parse_datetime,add_time_parts,winsorize,)

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class ETLConfig:
    root: Path
    raw_orders: Path
    raw_users: Path
    out_users: Path
    out_analytics: Path
    run_meta: Path


def load_inputs(cfg: ETLConfig) -> tuple[pd.DataFrame, pd.DataFrame]:
    orders_df = read_orders_csv(cfg.raw_orders)
    users_df = read_users_csv(cfg.raw_users)
    return orders_df, users_df


def transform(orders_raw: pd.DataFrame, users: pd.DataFrame) -> pd.DataFrame:
  
    require_columns(
        orders_raw,
        ["order_id", "user_id", "amount", "quantity", "created_at", "status"],
    )
    require_columns(users, ["user_id", "country", "signup_date"])

    assert_non_empty(orders_raw, "orders")
    assert_non_empty(users, "users")
    assert_unique_key(users, "user_id")

    orders = enforce_schema(orders_raw)

    clean_status = normalize_text(orders["status"])
    status_map = {
        "paid": "paid",
        "refund": "refund",
        "refunded": "refund",
    }
    orders["status_clean"] = apply_mapping(clean_status, status_map)

    orders = add_missing_flags(orders, ["amount", "quantity"])

    orders = parse_datetime(orders, col="created_at", utc=True)
    orders = add_time_parts(orders, ts_col="created_at")

    analytics = safe_left_join(
        orders,
        users,
        on="user_id",
        validate="many_to_one",
        
    )

    if len(analytics) != len(orders):
        raise ValueError("Unexpected row count after join")

    
    analytics["amount_winsor"] = winsorize(analytics["amount"])

    return analytics


def load_outputs(analytics: pd.DataFrame, users: pd.DataFrame, cfg: ETLConfig) -> None:
    write_parquet(users, cfg.out_users)
    write_parquet(analytics, cfg.out_analytics)


def write_run_meta(cfg: ETLConfig, *, analytics: pd.DataFrame) -> None:
    meta = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "rows_out": int(len(analytics)),
        "missing_created_at": int(analytics["created_at"].isna().sum()),
        "country_match_rate": 1.0 - float(analytics["country"].isna().mean()),
        "config": {k: str(v) for k, v in asdict(cfg).items()},
    }

    cfg.run_meta.parent.mkdir(parents=True, exist_ok=True)
    cfg.run_meta.write_text(
        json.dumps(meta, indent=2),
        encoding="utf-8",
    )


def run_etl(cfg: ETLConfig) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )

    log.info("Loading raw files")
    orders_raw, users = load_inputs(cfg)

    log.info("Transforming data")
    analytics = transform(orders_raw, users)

    log.info("Writing outputs")
    load_outputs(analytics, users, cfg)

    log.info("Saving run metadata")
    write_run_meta(cfg, analytics=analytics)

    log.info("ETL finished (%s rows)", len(analytics))
