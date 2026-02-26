def build_whatsapp_message(row: dict) -> str:
    name = row["Promoter"]
    basic = row.get("Basic Amount", 0)
    bonus = row.get("Bonus Amount", 0)
    route = row.get("Route Compliance", 0)
    new_product = row.get("New Product Penetration", 0)
    transport = row.get("Transport", 0)
    total = row.get("Total", 0)

    message = f"""
Dear {name},

Your salary breakdown for the previous month:

Basic Salary Amount: KES {basic:,.2f}
Monthly Sales Target Bonus Amount: KES {bonus:,.2f}
Route Compliance Amount: KES {route:,.2f}
New Product Penetration Amount: KES {new_product:,.2f}
Transport Allowance: KES {transport:,.2f}
Total Take Home: KES {total:,.2f}

Kindly review the above details carefully and confirm your salary using the form below:
https://forms.gle/kKqVG5LwxPuH6fNn8

If you notice any discrepancy, please dispute it in the form and provide full details for review.
Keep up the great work!

"""

    return message.strip()