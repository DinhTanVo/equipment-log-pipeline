# Equipment Log Pipeline

## Project Overview

A reusable Python pipeline designed to demonstrate how manufacturing engineers can retrieve, process, and validate semiconductor equipment measurements from different data sources.

The project separates database connections, SQL queries, field mappings, and data validation into independent modules, allowing new processes and queries to be added without rewriting the main pipeline.

## Equipment Data Retrieval Workflow

```mermaid
flowchart TD

    A["01. Configuration<br/>config.py<br/>Source, query, equipment ID, time range"]

    B{"02. Select Data Source"}

    C[("SQLite Database<br/>Simulated equipment data")]
    D["MES Response<br/>Simulated JSON data"]
    S[("SQL Server<br/>Proposed integration")]

    E["03A. SQL Extraction<br/>connection.py<br/>sql_query.py"]
    F["03B. MES Field Mapping<br/>mes_fields.py"]

    G["04. Standardize Records<br/>sources.py<br/>ID, equipment, timestamp, value, unit"]

    H["05. Data Validation<br/>transform.py<br/>Missing values, invalid data, duplicates"]

    I["Valid Measurements<br/>Clean and structured data"]
    J["Rejected Records<br/>Source ID and rejection reason"]

    K["06. JMP Integration<br/>jmp_loader.py<br/>Native JMP data table"]

    L["Engineering Analysis<br/>Distribution, Boxplot, SPC"]

    A --> B
    B --> C
    B --> D
    B -.-> S

    C --> E
    S -.-> E
    D --> F

    E --> G
    F --> G
    G --> H

    H -->|Valid| I
    H -->|Rejected| J

    I -.-> K
    K -.-> L

    classDef config fill:#17232D,stroke:#17232D,color:#FFFFFF
    classDef source fill:#EAF0F2,stroke:#526675,color:#17232D
    classDef process fill:#E0F2F0,stroke:#00796F,color:#17232D
    classDef decision fill:#FFF4DD,stroke:#C28A35,color:#17232D
    classDef valid fill:#00796F,stroke:#00796F,color:#FFFFFF
    classDef rejected fill:#FCE8E6,stroke:#B84A4A,color:#732828
    classDef optional fill:#EDF0F4,stroke:#68798A,color:#17232D,stroke-dasharray:5 5

    class A config
    class B decision
    class C,D source
    class E,F,G,H process
    class I valid
    class J rejected
    class S,K,L optional
```

**Solid arrows:** Implemented and tested demo workflow.

**Dashed arrows:** Proposed SQL Server and JMP integration.

**Note:** All equipment data is simulated. This workflow
represents a proposed engineering approach, not Intel's
confirmed internal data architecture.

### 01. Configuration

Define the data source, measurement query, equipment ID, and time window in `config.py`.

### 02. Data Connection

Connect to the selected database using `connection.py`.

- SQLite: Local simulated database.
- SQL Server: Optional server connection.
- MES: Simulated response for demonstrating alternative data retrieval.

### 03. Data Extraction and Mapping

Retrieve equipment measurements using predefined SQL queries or simulated MES records.

- `sql_query.py`: Stores reusable SQL queries.
- `mes_fields.py`: Maps MES fields to common column names.
- `sources.py`: Executes the selected retrieval method.

### 04. Data Transformation and Validation

Apply shared Python validation rules in `transform.py`:

- Identify missing values.
- Detect invalid measurements.
- Identify duplicate records.
- Flag conflicting records.
- Preserve source record IDs and rejection reasons.
- Standardize timestamps and measurement structure.

Valid measurements outside specification are retained for engineering investigation.

### 05. Engineering Analysis

Prepare validated measurements for statistical analysis.

The optional `jmp_loader.py` module is designed to load processed measurements directly into a native JMP data table without intermediate Excel or CSV files.

## Project Structure

| File | Responsibility |
|---|---|
| config.py | Run parameters and measurement profiles |
| connection.py | Database connection management |
| sql_query.py | Reusable SQL queries |
| mes_fields.py | MES field mapping |
| demo_data.py | Simulated equipment measurements |
| sources.py | Data extraction and mapping |
| transform.py | Data cleaning and validation |
| jmp_loader.py | Optional direct JMP integration |
| main.py | Main pipeline execution |
| tests/ | Pipeline validation tests |

## Technology Stack

- Python
- SQL
- SQLite
- SQL Server (integration-ready)
- MES (simulated response)
- JMP (integration-ready)

## Run the Demo

Python 3.11 or later is recommended.

```bash
python main.py
```

No external database server or third-party Python package is required for the default SQLite demo.

## Configuration

Modify `config.py` to change the retrieval parameters.

```python
SOURCE = "sqlite"
QUERY = "flip_chip_x_offset"
EQUIPMENT_ID = "E09A"
START_UTC = "2026-01-06T08:00:00Z"
END_UTC = "2026-01-06T09:00:00Z"
LOAD_INTO_JMP = False
```

## Supported Demo Processes

| Process | Measurement | Unit |
|---|---|---|
| Flip-chip attach | X placement offset | µm |
| Reflow | Peak temperature | °C |

## Demo Results

| Process | Extracted | Valid | Rejected |
|---|---:|---:|---:|
| Flip-chip attach | 5 | 2 | 3 |
| Reflow | 3 | 2 | 1 |

The SQLite and simulated MES sources produce equivalent measurement results and rejection reasons for the supplied fixtures.

## Extend the Pipeline

To add a new measurement query:

1. Add a named SQL query in `sql_query.py`.
2. Register the corresponding measurement profile in `config.py`.
3. Select the new query in `config.py`.
4. Run `main.py`.

Each SQL query must return the following common fields:

- source_record_id
- equipment_id
- timestamp_utc
- raw_value
- unit

The shared transformation and JMP-loading logic can remain egration

Install the optional Python dependency:

```bash
python -m pip install -r requirements-sqlserver.txt
```

Configure the connection string through the environment variable:

`SQLSERVER_CONNECTION_STRING`

Set the source in `config.py` to:

```python
SOURCE = "sqlserver"
```

An appropriate ODBC driver, database permissions, and compatible source tables are required.

Connection credentials must not be committed to GitHub.

## Optional JMP Integration

Run the pipeline inside JMP's integrated Python environment and enable:

```python
LOAD_INTO_JMP = True
```

The loader is designed to create a JMP data table directly from validated Python records.

## Testing

```bash
python -m unittest discover -s tests -v
```

Seven tests passed during local project validation, covering source consistency, invalid records, duplicate handling, time filtering, and query extensibility.

## Engineering Value

This project demonstrates a configurable approach to equipment data retrieval and preparation, supporting:

- Equipment troubleshooting.
- Process parameter investigation.
- Data quality and traceability.
- Statistical analysis preparation.
- Reusable manufacturing data workflows.

## Project Scope and Limitations

All equipment measurements are simulated for portfolio demonstration.

The SQLite and simulated MES retrieval paths have been tested. Live SQL Server and JMP integrations have not been verified.

This project illustrates a proposed manufacturing data workflow and does not represent Intel's confirmed internal systems or equipment data collection process.
