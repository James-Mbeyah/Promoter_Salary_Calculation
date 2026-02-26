# app/utils/validation.py
import pandas as pd
from fastapi import HTTPException

def validate_df(df: pd.DataFrame) -> None:
    required_cols = ['customer', 'promoter', 'work_hours', 'delivered_amt', 'route_coverage', 'date']
    missing = set(required_cols) - set(df.columns)
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing columns after mapping: {missing}")

    if not pd.api.types.is_datetime64_any_dtype(df['date']):
        raise HTTPException(status_code=400, detail="Date column must be convertible to datetime")

    # Additional checks (e.g., no negative values)
    if (df['work_hours'] < 0).any():
        raise HTTPException(status_code=400, detail="Work hours cannot be negative")
    if (df['delivered_amt'] < 0).any():
        raise HTTPException(status_code=400, detail="Delivered amount cannot be negative")
    if (df['route_coverage'] < 0).any() or (df['route_coverage'] > 1.0).any():  # After normalization
        raise HTTPException(status_code=400, detail="Route coverage must be between 0.0 and 1.0 after normalization")