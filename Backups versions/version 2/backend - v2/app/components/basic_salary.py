# CALCULATION OF THE BASIC SALARY
import pandas as pd
from collections import Counter

def calculate_basic_salary(df: pd.DataFrame) -> pd.DataFrame:
    groups = df.groupby('promoter')
    results = []
    for promoter, group in groups:
        # Determine customer (most frequent associated with the Salesman/Promoter)
        customer_counts = Counter(group['customer'])
        customer = customer_counts.most_common(1)[0][0] if customer_counts else ''

        # Work days - counting the number of days a Salesman reported to work
        day_groups = group.groupby('date')
        work_days = 0
        for _, day_group in day_groups:
            total_hours = day_group['work_hours'].sum()
            if total_hours > 0:
                work_days += 1

        basic_amount = 600 * work_days
        results.append({
            'Customer': customer,
            'Promoter': promoter,
            'Rate/day': 600,
            'Work Days': work_days,
            'Basic Amount': basic_amount
        })
    return pd.DataFrame(results)