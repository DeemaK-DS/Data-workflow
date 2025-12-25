import sys
import logging
from pathlib import Path
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from data_workflow.config import make_paths
from data_workflow.io import read_orders_csv, write_parquet,read_users_csv
from data_workflow.transforms import enforce_schema

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s: %(message)s"
)
log = logging.getLogger(__name__)

def main() -> None:
    p = make_paths(ROOT)
    orders = enforce_schema(read_orders_csv(p.raw / "orders.csv"))
    users = read_users_csv(p.raw / "users.csv")
    
    orders = enforce_schema(orders)
    
    log.info("Loaded rows: orders=%s users=%s", len(orders), len(users))
    log.info("Orders dtypes:\n%s", orders.dtypes)
    
    out_orders = p.processed / "orders.parquet"
    out_users = p.processed / "users.parquet"
    write_parquet(orders, out_orders)
    write_parquet(users, out_users)
    
    meta = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "rows": {
            "orders": int(len(orders)),
            "users": int(len(users)),
        },
        "outputs": {
            "orders": str(out_orders),
            "users": str(out_users),
        },
    }
    
    
    meta_path = p.processed / "_run_meta.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    log.info("Wrote: %s", p.processed)
    log.info("Run meta: %s", meta_path)
    
if __name__ == "__main__":
    main()

