import os
from contextlib import closing
from pathlib import Path

import pandas as pd
import psycopg2
from dotenv import dotenv_values
from psycopg2 import sql


COLUMNS = [
    "region", "peril", "status", "reported_date", "days_to_report",
    "days_open", "total_paid", "latitude", "longitude",
]


def database_settings():
    settings = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
    return (
        settings.get("DATABASE_URL", os.getenv("DATABASE_URL")) or "",
        settings.get("DB_SCHEMA", os.getenv("DB_SCHEMA")) or "w5_g3",
        settings.get("DB_SOURCE", os.getenv("DB_SOURCE")) or "claims_summary",
    )


def load_claims(database_url, schema, source):
    query = sql.SQL("SELECT {} FROM {}").format(
        sql.SQL(", ").join(map(sql.Identifier, COLUMNS)),
        sql.Identifier(schema, source),
    )
    with closing(psycopg2.connect(database_url, connect_timeout=5)) as connection:
        connection.set_session(readonly=True)
        with connection.cursor() as cursor:
            cursor.execute(query)
            return pd.DataFrame(cursor.fetchall(), columns=COLUMNS)
