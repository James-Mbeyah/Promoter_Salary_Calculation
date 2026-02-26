# ROUTE COMPLIANCE CALCULATION
import pandas as pd

def calculate_route_compliance(df: pd.DataFrame) -> pd.DataFrame:
    groups = df.groupby('promoter')
    results = []
    for promoter, group in groups:
        day_groups = group.groupby('date')
        total_bonus = 0
        for _, day_group in day_groups:
            total_hours = day_group['work_hours'].sum()
            if total_hours > 0:
                daily_route = day_group['route_coverage'].mean()
                if daily_route >= 1.0:
                    total_bonus += 120
                elif daily_route >= 0.9:
                    total_bonus += 100
                elif daily_route >= 0.8:
                    total_bonus += 80
                else:
                    total_bonus += 0
        results.append({
            'Promoter': promoter,
            'Route Compliance': total_bonus
        })
    return pd.DataFrame(results)