# Equipment Log Pipeline

A small Python portfolio project that retrieves simulated semiconductor equipment measurements, validates them, and prepares them for analysis. **No desktop app, database server, or Excel file is required for the demo.** The example schema and workflow are illustrative, not a description of Intel's systems.

## Run the demo

Use Python 3.11 or later. Open a terminal in the extracted folder and run:

```sh
python main.py
```

The default run creates an in-memory SQLite database, loads the simulated flip-chip records, and prints **5 extracted, 2 valid, and 3 rejected**. The database disappears when the run ends. There are no third-party dependencies for the SQLite or MES fixture demo.

| Try this in `config.py` | What you should see |
| --- | --- |
| Keep `SOURCE = "sqlite"` and the default query | `F001` and `F004` both survive, even though both read `0.18 um`. |
| Set `SOURCE = "mes_fixture"` and leave the other settings alone | The same valid IDs and values and the same rejection reasons, with different source metadata. |
| Set `QUERY = "reflow_peak_temp"` and `EQUIPMENT_ID = "OVEN-01"` | `3 extracted, 2 valid, 1 rejected` in either demo source. |

## How the pipeline works

| Step | File | What to look for |
| --- | --- | --- |
| 1. Select the run | [`config.py`](config.py) | Change the source, query key, equipment ID, and UTC time window. |
| 2. Open the database | [`connection.py`](connection.py) | SQLite opens locally. SQL Server reads the connection string from the environment. The MES fixture does not use a database connection. |
| 3. Retrieve and map | [`sources.py`](sources.py), [`sql_query.py`](sql_query.py), [`mes_fields.py`](mes_fields.py) | `sources.py` selects a named query and binds the equipment and time values, or applies the MES field mapping to a fixture. |
| 4. Validate | [`transform.py`](transform.py) | Flag null, invalid, duplicate, or conflicting records. Preserve source IDs and do not discard valid out-of-spec readings. |
| 5. Review or load | [`main.py`](main.py), [`jmp_loader.py`](jmp_loader.py) | Print valid and rejected records, or optionally create a native JMP data table. |

Read `main.py` first. The central two lines are:

```python
rows = fetch(source, query, equipment, start, end)
return validate(rows, source, config.QUERY_PROFILES[query])
```

The first line changes its retrieval method based on the source. The second applies the same validation regardless of source. The demo reads measurement rows; it does not parse free-form equipment log text or join live sources.

## Add a query without changing the pipeline

1. Add a named entry to `SQL_QUERIES` in `sql_query.py`. Put the SQL in a triple-quoted string. Keep the three `?` placeholders in order: equipment ID, inclusive start, exclusive end. Return `source_record_id`, `equipment_id`, `timestamp_utc`, `raw_value`, and `unit`.
2. Add a matching `QUERY_PROFILES` entry in `config.py` with the process, parameter label, and expected unit. Select that key as `QUERY`.
3. Make sure the source contains the fields your SQL selects. If you also want a matching MES demo, register a fixture for that query in `demo_data.py`.

To change how a simulated MES payload maps to the shared fields, edit `MES_FIELDS` in `mes_fields.py`. The keys are the common field names; the values are the names in the MES payload.

The query selects the actual measurement column. Changing only the parameter label does not change the data. Use a stable source record ID unique within the selected query result; if the source only has a composite key, return a stable composite ID in the query.

## Optional connections

- **SQL Server:** Install the matching SQL Server ODBC driver and `python -m pip install -r requirements-sqlserver.txt`. Set `SQLSERVER_CONNECTION_STRING` outside the repository and use a read-only account. Set `SOURCE = "sqlserver"`. The provided queries assume the demo table and timestamp conventions. For a real source, adapt the schema names and parameter types to the actual database. The demo's fixed-width UTC text comparisons are not a substitute for handling a production datetime column. No automatic fallback to SQLite is used.
- **JMP:** The optional loader is intended for JMP's integrated Python environment. Open `main.py` there with the project folder on Python's import path, and set `LOAD_INTO_JMP = True`. The loader creates a numeric measurement column and retains timestamps as text. It does not create a chart. No intermediate Excel or CSV file is required by this loader.
- **MES API:** `mes_fixture` is a simulated response, not a live API connection. A real API adapter would need the approved endpoint, authentication, and pagination before returning the same five fields.

**Verification boundary:** The SQLite and MES fixture paths are tested. Live SQL Server and JMP were not tested. No credentials or real equipment data are included.

## Tests and GitHub upload

```sh
python -m unittest discover -s tests -v
```

Extract the ZIP and upload the **contents** of `equipment-log-pipeline/` to your repository so `README.md` is at the repository root. GitHub displays the code and README; the demo runs with Python, not on GitHub Pages.

If you already uploaded the previous version, upload these updated files and remove the old `queries/` directory from your repository. It is no longer used.
