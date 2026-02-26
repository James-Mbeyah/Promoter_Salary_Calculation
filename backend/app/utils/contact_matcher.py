import pandas as pd
import re

def normalize_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip().lower()

def normalize_phone(phone):
    if pd.isna(phone):
        return None
    phone = str(phone)
    phone = re.sub(r"[^\d]", "", phone)
    if phone.startswith("07"):
        return "254" + phone[1:]
    if phone.startswith("7"):
        return "254" + phone
    if phone.startswith("254"):
        return phone
    if phone.startswith("0"):
        return "254" + phone[1:]
    return None

def match_contacts(salary_df: pd.DataFrame, contacts_df: pd.DataFrame):
    contacts_df.columns = contacts_df.columns.str.lower().str.strip()
    rename_map = {}
    for col in contacts_df.columns:
        if "name" in col or "promoter" in col:
            rename_map[col] = "name"
        elif "phone" in col or "mpesa" in col:
            rename_map[col] = "phone"
    contacts_df = contacts_df.rename(columns=rename_map)

    contacts_df["name_norm"] = contacts_df["name"].apply(normalize_text)
    contacts_df["phone_norm"] = contacts_df["phone"].apply(normalize_phone)

    salary_df["promoter_norm"] = salary_df["Promoter"].apply(normalize_text)

    results = []
    for _, row in salary_df.iterrows():
        name_norm = row["promoter_norm"]
        match = contacts_df[contacts_df["name_norm"] == name_norm]
        if match.empty:
            match = contacts_df[contacts_df["name_norm"].str.startswith(name_norm)]
        if match.empty:
            match = contacts_df[contacts_df["name_norm"].str.contains(name_norm, na=False)]

        phone = None
        if not match.empty:
            phone = match.iloc[0]["phone_norm"]

        if phone and re.match(r'^254\d{9}$', phone):
            data = row.to_dict()
            data["phone"] = phone
            results.append(data)

    matched_df = pd.DataFrame(results)
    print("\n===== MATCH RESULTS =====")
    print(matched_df[["Promoter", "phone", "Total"]])
    return matched_df