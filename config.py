"""Edit this file for a normal run. Do not store credentials here."""
SOURCE = "sqlite"  # sqlite, mes_fixture, or sqlserver
QUERY = "flip_chip_x_offset"
EQUIPMENT_ID = "E09A"
START_UTC = "2026-01-06T08:00:00Z"
END_UTC = "2026-01-06T09:00:00Z"
LOAD_INTO_JMP = False
SQLSERVER_CONNECTION_ENV = "SQLSERVER_CONNECTION_STRING"

QUERY_PROFILES = {
    "flip_chip_x_offset": {
        "process": "flip_chip_attach",
        "parameter": "X placement offset",
        "unit": "um",
    },
    "reflow_peak_temp": {
        "process": "reflow",
        "parameter": "Peak temperature",
        "unit": "degC",
    },
}
