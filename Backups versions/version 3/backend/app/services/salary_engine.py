# app/services/salary_engine.py
import pandas as pd
from app.components.basic_salary import calculate_basic_salary
from app.components.monthly_bonus import calculate_monthly_bonus
from app.components.route_compliance import calculate_route_compliance
from app.components.new_product import calculate_new_product
from app.components.transport import calculate_transport

def calculate_salary(df: pd.DataFrame, master_df: pd.DataFrame | None = None) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()

    basic = calculate_basic_salary(df)
    bonus = calculate_monthly_bonus(df)
    route = calculate_route_compliance(df)
    new_p = calculate_new_product(df)
    trans = calculate_transport(df, master_df)

    calculated = basic.merge(bonus, on='Promoter', how='left') \
                      .merge(route, on='Promoter', how='left') \
                      .merge(new_p, on='Promoter', how='left') \
                      .merge(trans, on='Promoter', how='left')

    calculated['Total'] = (
        calculated['Basic Amount'] + calculated['Bonus Amount'] + calculated['Route Compliance'] +
        calculated['New Product Penetration'] + calculated['Transport']
    )

    columns = [
        'Customer', 'Promoter', 'Rate/day', 'Work Days', 'Basic Amount',
        'Target', 'Achievement', 'Achievement Rate', 'Base', 'Bonus Amount',
        'Route Compliance', 'New Product Penetration', 'Transport', 'Total'
    ]
    calculated = calculated[columns]

    return calculated
