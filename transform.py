"""Validate measurements once, regardless of the retrieval source."""
from collections import defaultdict
from datetime import datetime, timezone
import math

COMPARE = ("equipment_id", "timestamp_utc", "raw_value", "unit")


def validate(rows, source, profile):
    clean, rejected = [], []
    groups = defaultdict(list)

    def reject(row, reason):
        rejected.append({**row, "source": source, "reason": reason})

    for row in rows:
        record_id = row["source_record_id"]
        if record_id is None or not str(record_id).strip():
            reject(row, "Missing source record ID")
        else:
            groups[str(record_id)].append(row)

    for record_id, group in groups.items():
        first = group[0]
        signature = tuple(first[key] for key in COMPARE)
        if any(tuple(row[key] for key in COMPARE) != signature for row in group[1:]):
            for row in group:
                reject(row, "Conflicting rows for the same source ID")
            continue
        for row in group[1:]:
            reject(row, "Exact duplicate")
        try:
            if first["unit"] != profile["unit"]:
                raise ValueError("Unexpected unit")
            raw_value = first["raw_value"]
            if raw_value is None:
                raise ValueError("Missing measurement")
            if isinstance(raw_value, bool):
                raise ValueError("Boolean is not a measurement")
            try:
                value = float(raw_value)
            except (TypeError, ValueError, OverflowError):
                raise ValueError("Invalid numeric measurement") from None
            if not math.isfinite(value):
                raise ValueError("Non-finite measurement")
            stamp = datetime.fromisoformat(str(first["timestamp_utc"]).replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                raise ValueError("Timestamp has no timezone")
        except (ValueError, TypeError) as exc:
            reject(first, str(exc))
            continue
        clean.append({
            "source": source,
            "process_step": profile["process"],
            "source_record_id": record_id,
            "equipment_id": first["equipment_id"],
            "timestamp_utc": stamp.astimezone(timezone.utc).isoformat(timespec="microseconds"),
            "parameter": profile["parameter"],
            "value": value,
            "unit": first["unit"],
        })
    clean.sort(key=lambda row: (row["timestamp_utc"], row["source_record_id"]))
    return clean, rejected
