"""Small simulated fixtures. Not production data or a real MES response."""
# Each fixture intentionally includes the same observations in two source formats.
FLIP_CHIP = [
    ("F001", "E09A", "2026-01-06T08:01:00Z", 0.18),
    ("F001", "E09A", "2026-01-06T08:01:00Z", 0.18),
    ("F002", "E09A", "2026-01-06T08:02:00Z", None),
    ("F003", "E09A", "2026-01-06T08:03:00Z", "ERR"),
    ("F004", "E09A", "2026-01-06T08:04:00Z", 0.18),
]
REFLOW = [
    ("R001", "OVEN-01", "2026-01-06T08:01:00Z", 243.6),
    ("R002", "OVEN-01", "2026-01-06T08:02:00Z", 245.1),
    ("R003", "OVEN-01", "2026-01-06T08:03:00Z", None),
]


def seed_sqlite(db):
    db.executescript("""
        CREATE TABLE flip_chip_log (
            record_id TEXT, tool_id TEXT, recorded_at TEXT, x_offset_um
        );
        CREATE TABLE reflow_log (
            sample_id TEXT, oven_id TEXT, sample_time TEXT, peak_temp_c
        );
    """)
    db.executemany("INSERT INTO flip_chip_log VALUES (?, ?, ?, ?)", FLIP_CHIP)
    db.executemany("INSERT INTO reflow_log VALUES (?, ?, ?, ?)", REFLOW)
    db.commit()


def mes_rows(rows, unit):
    return [
        dict(eventId=key, equipmentId=equipment, capturedAt=timestamp,
             reading=value, engineeringUnit=unit)
        for key, equipment, timestamp, value in rows
    ]


# Keyed by query, not process, so X and Y offset can be separate measurements.
MES_FIXTURES = {
    "flip_chip_x_offset": mes_rows(FLIP_CHIP, "um"),
    "reflow_peak_temp": mes_rows(REFLOW, "degC"),
}
