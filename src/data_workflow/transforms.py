
## this page is for data processing 



import pandas as pd

def enforce_schema(df: pd.DataFrame) -> pd.DataFrame:
   return df.assign(
    order_id=df["order_id"].astype("string") ,
        user_id=df["user_id"].astype("string"),
        amount = pd.to_numeric(df["amount"],errors='coerce').astype("float64"),
        quantity= pd.to_numeric(df["quantity"],errors='coerce').astype("Int64"),
    )

def missingness_report(df: pd.DataFrame) -> pd.DataFrame:
    n_missing = df.isna().sum()
    p_missing = n_missing / len(df) * 100
    report = pd.DataFrame({"n_missing": n_missing, "p_missing": p_missing})
    report = report.sort_values(by="p_missing", ascending=False)
    return report


def add_missing_flags(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    for col in cols:
        flag_col = f"{col}__isna"  
        df[flag_col] = df[col].isna()
    return df


def normalize_text(s: pd.Series) -> pd.Series:
    s = s.str.strip()
    s = s.str.casefold()
    s = s.str.replace(r"\s+", " ", regex=True)
    return s 

def apply_mapping(s: pd.Series, mapping: dict[str, str]) -> pd.Series:
    return s.map(mapping).fillna(s) 


def dedupe_keep_latest(df: pd.DataFrame, key_cols: list[str], ts_col: str) -> pd.DataFrame:
    df = df.sort_values(by=ts_col, ascending=False)
    df = df.drop_duplicates(subset=key_cols, keep="first")
    df = df.reset_index(drop=True)
    return df


def parse_datetime(df: pd.DataFrame, col: str, *, utc: bool = True) -> pd.DataFrame:
    return df.assign(
        **{col: pd.to_datetime(df[col], errors="coerce", utc=utc)}
    )
    
def add_time_parts(df: pd.DataFrame, ts_col: str) -> pd.DataFrame:
    ts = df[ts_col]
    return df.assign(
    date=ts.dt.date,
    year=ts.dt.year,
    month=ts.dt.to_period("M").astype("string"),
    dow=ts.dt.day_name(),
    hour=ts.dt.hour,
)
    
        

def iqr_bounds(s: pd.Series, k: float = 1.5) -> tuple[float, float]:
    Q1 = s.quantile(0.25)
    Q3 = s.quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - k * IQR
    upper = Q3 + k * IQR
    return (lower, upper)


def winsorize(s: pd.Series, lo: float = 0.01, hi: float = 0.99) -> pd.Series:
    lower = s.quantile(lo)
    upper = s.quantile(hi)
    return s.clip(lower=lower, upper=upper)

