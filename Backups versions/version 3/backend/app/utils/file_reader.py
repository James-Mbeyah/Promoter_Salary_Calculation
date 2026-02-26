# app/utils/file_reader.py
import pandas as pd
from io import BytesIO

def read_master_file(filename: str, bytes_data: bytes) -> pd.DataFrame:
    io = BytesIO(bytes_data)
    if filename.lower().endswith('.csv'):
        return pd.read_csv(io)
    else:
        return pd.read_excel(io)