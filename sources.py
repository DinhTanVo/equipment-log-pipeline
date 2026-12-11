"""Retrieve rows and map each source to the same five fields."""
from contextlib import closing

from connection import connect
from demo_data import MES_FIXTURES, seed_sqlite
from mes_fields import MES_FIELDS
from sql_query import SQL_QUERIES

REQUIRED_COLUMNS = {"source_record_id", "equipment_id", "timestamp_utc", "raw_value", "unit"}


def fetch_sql(source, query, equipment, start, end):
    if query not in SQL_QUERIES:
        raise ValueError(f"No SQL query registered for {query!r} in sql_query.py.")
    sql = SQL_QUERIES[query]
    with closing(connect(source)) as db:
        if source == "sqlite":
            seed_sqlite(db)
            db.execute("PRAGMA query_only = ON")
        with closing(db.cursor()) as cursor:
            cursor.execute(sql, (equipment, start, end))
            if cursor.description is None:
                raise ValueError("The query must return a result set.")
            columns = [column[0].lower() for column in cursor.description]
            if len(columns) != len(set(columns)) or not REQUIRED_COLUMNS.issubset(columns):
                raise ValueError("Query must return the five documented aliases without duplicates.")
            return [dict(zip(columns, row)) for row in cursor.fetchall()]


def fetch_mes(query, equipment, start, end):
    if query not in MES_FIXTURES:
        raise ValueError(f"No simulated MES fixture registered for {query!r}.")
    records = []
    for payload in MES_FIXTURES[query]:
        if payload["equipmentId"] != equipment:
            continue
        # Fixtures use fixed-width UTC text. A live adapter needs its own
        # timestamp and request handling based on the actual API contract.
        if not start <= payload["capturedAt"] < end:
            continue
        row = {field: payload.get(key) for field, key in MES_FIELDS.items()}
        records.append({**row, "original_payload": payload.copy()})
    return records


def fetch(source, query, equipment, start, end):
    if source == "mes_fixture":
        return fetch_mes(query, equipment, start, end)
    if source in {"sqlite", "sqlserver"}:
        return fetch_sql(source, query, equipment, start, end)
    raise ValueError(f"Unknown source: {source}")
