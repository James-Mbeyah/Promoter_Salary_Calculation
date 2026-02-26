# CALCULATING MONTHLY SALES BONUS
import pandas as pd

def calculate_monthly_bonus(df: pd.DataFrame) -> pd.DataFrame:
    groups = df.groupby('promoter')
    results = []
    for promoter, group in groups:
        achievement = group['delivered_amt'].sum()
        
        # Target can be adjusted based on the Monthly target set for that month
        target = 1500000
        rate = (achievement / target) * 100 if target != 0 else 0
        rounded_rate = round(rate)  
        
        base = 6000
        
        if rate >= 120:
            multiplier = 1.2
        elif rate >= 100:
            multiplier = 1.0
        elif rate >= 80:
            multiplier = 0.8
        else:
            multiplier = 0
        bonus_amount = base * multiplier
        
        results.append({
            'Promoter': promoter,
            'Target': target,
            'Achievement': achievement,
            'Achievement Rate': rounded_rate,  
            'Base': base,
            'Bonus Amount': bonus_amount
        })
    return pd.DataFrame(results)