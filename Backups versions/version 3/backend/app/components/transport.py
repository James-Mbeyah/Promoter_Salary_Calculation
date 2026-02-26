# TRANSPORT CALCULATION
import pandas as pd

def calculate_transport(df: pd.DataFrame, master_df: pd.DataFrame | None = None) -> pd.DataFrame:
    promoters = df['promoter'].unique()
    results = []
    default_transport = 4000
    for promoter in promoters:
        transport = default_transport
        if master_df is not None:
            match = master_df[master_df['Promoter'].str.lower() == promoter.lower()]
            if not match.empty:
                transport = match['Transport'].iloc[0]
        results.append({
            'Promoter': promoter,
            'Transport': transport
        })
    return pd.DataFrame(results)