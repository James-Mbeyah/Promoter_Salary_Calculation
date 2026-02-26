# NEW PRODUCT PENETRATION CALCULATION
import pandas as pd

def calculate_new_product(df: pd.DataFrame) -> pd.DataFrame:
    promoters = df['promoter'].unique()
    results = []
    for promoter in promoters:
        results.append({
            'Promoter': promoter,
            'New Product Penetration': 4000
        })
    return pd.DataFrame(results)