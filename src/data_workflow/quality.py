import pandas as pd

def require_columns(df: pd.DataFrame, cols: list[str]) -> None:   
    missing_cols = [col for col in cols if col not in df.columns]
    assert not missing_cols, f"Missing columns: {missing_cols}"       
          
def assert_non_empty(df: pd.DataFrame, name: str = "df") -> None:
        assert len(df) > 0, f"{name} has 0 rows"
          
                         
def assert_unique_key(df: pd.DataFrame, key: str, *, allow_na: bool = False) -> None:
    if not allow_na:
        assert df[key].notna().all(), f"{key} contains NA"
    dup = df[key].duplicated(keep=False) & df[key].notna()
    assert not dup.any(), f"{key} not unique; {dup.sum()} duplicate rows"


def assert_in_range(s: pd.Series, lo=None, hi=None, name: str = "value") -> None: 
    x= s.dropna()
    if lo is not None:
        if (x < lo).any():
            assert False, f"{name} contains values below the minimum of {lo}."
    if hi is not None:
        if (x > hi).any():
            assert False, f"{name} contains values above the maximum of {hi}."
          
   