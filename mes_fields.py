"""Map common pipeline fields to names in the simulated MES export."""

MES_FIELDS = {
    "source_record_id": "eventId",
    "equipment_id": "equipmentId",
    "timestamp_utc": "capturedAt",
    "raw_value": "reading",
    "unit": "engineeringUnit",
}
