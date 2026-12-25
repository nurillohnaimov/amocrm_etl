import os
import time

import pandas as pd
import requests
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv(override=True)


# 1. EXTRACT
def get_all(entity):
    subdomain = os.getenv("AMO_SUBDOMAIN")
    headers = {"Authorization": f"Bearer {os.getenv('AMO_TOKEN')}"}
    url = f"https://{subdomain}.amocrm.ru/api/v4/{entity}"

    result = []
    page = 1
    while True:
        response = requests.get(url, headers=headers, params={"limit": 250, "page": page}, timeout=30)
        if response.status_code == 204:
            break
        response.raise_for_status()
        result.extend(response.json()["_embedded"][entity])
        page += 1
        time.sleep(0.2)
    return result


# 2. TRANSFORM
def make_main_table(rows):
    df = pd.json_normalize(rows)

    # nested ustunlarni olib tashlash
    nested = [c for c in df.columns
              if c == "custom_fields_values" or c.startswith(("_links", "_embedded"))]
    df = df.drop(columns=nested)

    # dublikatlarni o'chirish
    df = df.drop_duplicates(subset="id")

    # Unix vaqtini sanaga aylantirish (Toshkent vaqti)
    for col in [c for c in df.columns if c.endswith("_at")]:
        seconds = pd.to_numeric(df[col], errors="coerce")
        df[col] = (pd.to_datetime(seconds, unit="s", utc=True)
                   .dt.tz_convert("Asia/Tashkent")
                   .dt.tz_localize(None))
    return df


def make_fields_table(rows, id_name):
    records = []
    for row in rows:
        for field in row.get("custom_fields_values") or []:
            for item in field["values"]:
                records.append({
                    id_name: row["id"],
                    "field_id": field.get("field_id"),
                    "field_name": field.get("field_name"),
                    "field_code": field.get("field_code"),
                    "value": str(item.get("value", "")).strip(),
                    "enum_id": item.get("enum_id"),
                    "enum_code": item.get("enum_code"),
                })
    columns = [id_name, "field_id", "field_name", "field_code", "value", "enum_id", "enum_code"]
    df = pd.DataFrame(records, columns=columns)
    df["enum_id"] = df["enum_id"].astype("Int64")
    return df.drop_duplicates()


def check_errors(tables):
    for name in ["leads", "contacts", "companies"]:
        df = tables[name]
        if "name" in df.columns:
            empty = (df["name"].fillna("").str.strip() == "").sum()
            print(f"{name}: nomi bo'sh = {empty}")
    if "price" in tables["leads"].columns:
        price = tables["leads"]["price"].fillna(0)
        print(f"leads: narxi 0 = {(price == 0).sum()}, manfiy = {(price < 0).sum()}")


def transform(leads, contacts, companies):
    tables = {
        "leads": make_main_table(leads),
        "contacts": make_main_table(contacts),
        "companies": make_main_table(companies),
        "contact_fields": make_fields_table(contacts, "contact_id"),
        "company_fields": make_fields_table(companies, "company_id"),
    }
    check_errors(tables)
    return tables


# 3. LOAD
def get_engine():
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("AMO_DB_HOST", "host.docker.internal"),
        port=int(os.getenv("AMO_DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "amocrm_etl"),
    )
    return create_engine(url)


def load(tables, engine):
    # hammasi yuklanadi yoki hech narsa o'zgarmaydi
    with engine.begin() as con:
        for name, df in tables.items():
            df.to_sql(name, con, if_exists="replace", index=False)
            print(f"{name} yuklandi: {len(df)} qator")


def run_etl():
    leads = get_all("leads")
    contacts = get_all("contacts")
    companies = get_all("companies")
    print("Extract:", len(leads), len(contacts), len(companies))

    if not leads or not contacts:
        raise ValueError("API bo'sh ma'lumot qaytardi, baza o'zgartirilmadi")

    load(transform(leads, contacts, companies), get_engine())


if __name__ == "__main__":
    run_etl()
