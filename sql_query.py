"""Named SQL queries. Bind equipment ID, inclusive start, exclusive end."""

SQL_QUERIES = {
    'flip_chip_x_offset': """
        SELECT record_id   AS source_record_id,
               tool_id     AS equipment_id,
               recorded_at AS timestamp_utc,
               x_offset_um AS raw_value,
               'um'        AS unit
        FROM flip_chip_log
        WHERE tool_id = ? AND recorded_at >= ? AND recorded_at < ?
        ORDER BY recorded_at, record_id;
    """,
    'reflow_peak_temp': """
        SELECT sample_id   AS source_record_id,
               oven_id     AS equipment_id,
               sample_time AS timestamp_utc,
               peak_temp_c AS raw_value,
               'degC'      AS unit
        FROM reflow_log
        WHERE oven_id = ? AND sample_time >= ? AND sample_time < ?
        ORDER BY sample_time, sample_id;
    """,
}
