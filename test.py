import os
import requests
from dotenv import load_dotenv

load_dotenv()
subdomain = os.getenv("AMO_SUBDOMAIN")
token = os.getenv("AMO_TOKEN")

url = f"https://{subdomain}.amocrm.ru/api/v4/leads"
headers = {"Authorization": f"Bearer {token}"}

response = requests.get(url, headers=headers, params={"limit": 3}, timeout=30)
print(response.status_code)
print(response.text[:500])

import json

data = response.json()
lead = data["_embedded"]["leads"][0]
print(json.dumps(lead, indent=2, ensure_ascii=False))



import time

def get_all(entity):
    result = []
    page = 1
    while True:
        url = f"https://{subdomain}.amocrm.ru/api/v4/{entity}"
        response = requests.get(url, headers=headers, params={"limit": 250, "page": page}, timeout=30)
        if response.status_code == 204:
            break
        response.raise_for_status()
        result.extend(response.json()["_embedded"][entity])
        page += 1
        time.sleep(0.2)
    return result

leads = get_all("leads")
contacts = get_all("contacts")
companies = get_all("companies")

print(len(leads), len(contacts), len(companies))


import json

os.makedirs("data/raw", exist_ok=True)

for name, rows in [("leads", leads), ("contacts", contacts), ("companies", companies)]:
    with open(f"data/raw/{name}.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(name, "saqlandi:", len(rows))



import pandas as pd

for name, rows in [("leads", leads), ("contacts", contacts), ("companies", companies)]:
    df = pd.DataFrame(rows)
    nested = []
    for col in df.columns:
        if df[col].apply(lambda x: isinstance(x, (dict, list))).any():
            nested.append(col)
    print(name, df.shape)
    print("nested:", nested)


print("CONTACT custom_fields_values:")
print(json.dumps(contacts[0]["custom_fields_values"], indent=2, ensure_ascii=False))

print("CONTACT _embedded:")
print(json.dumps(contacts[0]["_embedded"], indent=2, ensure_ascii=False))

print("LEAD _embedded:")
print(json.dumps(leads[0]["_embedded"], indent=2, ensure_ascii=False))

import pandas as pd

datasets = {
    "leads": leads,
    "contacts": contacts,
    "companies": companies
}

for name, rows in datasets.items():

    df = pd.DataFrame(rows)

    print(f"\n========== {name.upper()} ==========")

    for col in df.columns:

        dict_count = df[col].apply(
            lambda x: isinstance(x, dict)
        ).sum()

        list_count = df[col].apply(
            lambda x: isinstance(x, list)
        ).sum()

        null_count = df[col].isna().sum()

        if dict_count > 0 or list_count > 0:

            print(f"\nColumn: {col}")
            print("Dictionary:", dict_count)
            print("List:", list_count)
            print("NULL:", null_count)

            sample = df[col].dropna()

            if len(sample) > 0:
                print("Sample:", sample.iloc[0])



# CONTACTS custom_fields_values tahlili

contacts_df = pd.DataFrame(contacts)

print("Umumiy CONTACTS:", len(contacts_df))

print("\nNULL qiymatlar:")
print(contacts_df["custom_fields_values"].isna().sum())

print("\nBo'sh listlar:")
print(
    contacts_df["custom_fields_values"].apply(
        lambda x: isinstance(x, list) and len(x) == 0
    ).sum()
)

print("\nCustom fields mavjud bo'lgan kontaktlar:")
print(
    contacts_df["custom_fields_values"].apply(
        lambda x: isinstance(x, list) and len(x) > 0
    ).sum()
)


# Birinchi kontaktning custom fields ma'lumotlari

sample = contacts_df[
    contacts_df["custom_fields_values"].apply(
        lambda x: isinstance(x, list) and len(x) > 0
    )
].iloc[0]

print(
    json.dumps(
        sample["custom_fields_values"],
        indent=4,
        ensure_ascii=False
    )
)


import pandas as pd

leads_df = pd.json_normalize(leads)
contacts_df = pd.json_normalize(contacts)
companies_df = pd.json_normalize(companies)

print("LEADS:", leads_df.shape)
print("CONTACTS:", contacts_df.shape)
print("COMPANIES:", companies_df.shape)

print("\nLEADS COLUMNS:")
print(leads_df.columns.tolist())

print("\nCONTACTS COLUMNS:")
print(contacts_df.columns.tolist())

print("\nCOMPANIES COLUMNS:")
print(companies_df.columns.tolist())


datasets = {
    "leads": leads_df,
    "contacts": contacts_df,
    "companies": companies_df
}

for name, df in datasets.items():
    print(f"\n===== {name.upper()} =====")

    for col in df.columns:
        if df[col].apply(lambda x: isinstance(x, list)).any():
            print(f"\nNested column: {col}")
            print(df[col].iloc[0])


datasets = {
    "leads": leads_df,
    "contacts": contacts_df,
    "companies": companies_df
}

for name, df in datasets.items():

    print(f"\n===== {name.upper()} =====")

    for col in df.columns:

        if df[col].apply(lambda x: isinstance(x, list)).any():

            print(f"\nNested column: {col}")

            sample = df[col].dropna()

            if not sample.empty:
                print(sample.iloc[0])

# Faqat custom_fields_values mavjud bo'lgan kontaktlar
contacts_data = [
    row for row in contacts
    if isinstance(row.get("custom_fields_values"), list)
]

# Nested listni DataFrame ga aylantirish
contact_fields_df = pd.json_normalize(
    contacts_data,
    record_path="custom_fields_values",
    meta=["id"],
    meta_prefix="contact_"
)

print(contact_fields_df.head())
print(contact_fields_df.shape)

contact_fields_df = contact_fields_df.explode("values")

values_df = pd.json_normalize(contact_fields_df["values"])

contact_fields_df = pd.concat(
    [
        contact_fields_df.drop(columns=["values"]).reset_index(drop=True),
        values_df.reset_index(drop=True)
    ],
    axis=1
)

print(contact_fields_df.head(10))



print(contact_fields_df.columns.tolist())

print(
    contact_fields_df[
        ["contact_id", "field_name", "value", "enum_id", "enum_code"]
    ].head(10)
)

print("Shape:", contact_fields_df.shape)


companies_data = [
    row for row in companies
    if isinstance(row.get("custom_fields_values"), list)
]

company_fields_df = pd.json_normalize(
    companies_data,
    record_path="custom_fields_values",
    meta=["id"],
    meta_prefix="company_"
)

company_fields_df = company_fields_df.explode("values")

values_df = pd.json_normalize(company_fields_df["values"])

company_fields_df = pd.concat(
    [
        company_fields_df.drop(columns=["values"]).reset_index(drop=True),
        values_df.reset_index(drop=True)
    ],
    axis=1
)

print(company_fields_df.head())
print(company_fields_df.shape)

print("LEADS:", leads_df.shape)
print("CONTACTS:", contacts_df.shape)
print("COMPANIES:", companies_df.shape)

print("CONTACT FIELDS:", contact_fields_df.shape)
print("COMPANY FIELDS:", company_fields_df.shape)


leads_df = leads_df.drop(
    columns=["_embedded.tags", "_embedded.companies"],
    errors="ignore"
)

contacts_df = contacts_df.drop(
    columns=[
        "custom_fields_values",
        "_embedded.tags",
        "_embedded.companies"
    ],
    errors="ignore"
)

companies_df = companies_df.drop(
    columns=[
        "custom_fields_values",
        "_embedded.tags",
        "_embedded.companies"
    ],
    errors="ignore"
)


for name, df in datasets.items():
    print(name, df.shape)

for name, df in datasets.items():
    print(name, df.shape)
    print(df.columns.tolist())
    print("-" * 50)




from sqlalchemy import create_engine

user = "postgres"
password = "gorgeous712"
host = "localhost"
port = "5432"
database = "amocrm_etl"

engine = create_engine(
    f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"
)

print("PostgreSQL connection:", engine.connect())

for table_name, df in datasets.items():

    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="replace",
        index=False
    )

    print(f"{table_name} muvaffaqiyatli yuklandi: {len(df)} rows")










































