"""Run the selected query or fixture through the shared pipeline."""
from datetime import datetime
from pprint import pprint

import config
from jmp_loader import load_into_jmp
from sources import fetch
from transform import validate


def run(source, query, equipment, start, end):
    if query not in config.QUERY_PROFILES:
        raise ValueError(f"Register {query!r} in config.QUERY_PROFILES first.")
    if not equipment.strip():
        raise ValueError("Equipment ID must not be blank.")
    for value in (start, end):
        parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
        if parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != value:
            raise ValueError("Use YYYY-MM-DDTHH:MM:SSZ for the demo time window.")
    if start >= end:
        raise ValueError("Start must precede end.")
    rows = fetch(source, query, equipment, start, end)
    return validate(rows, source, config.QUERY_PROFILES[query])


def main():
    clean, rejected = run(config.SOURCE, config.QUERY, config.EQUIPMENT_ID,
                          config.START_UTC, config.END_UTC)
    print(f"Source: {config.SOURCE} | Query: {config.QUERY}")
    print(f"Extracted: {len(clean) + len(rejected)} | Valid: {len(clean)} | Rejected: {len(rejected)}")
    print("Valid measurements:")
    pprint(clean, sort_dicts=False)
    print("Rejected records:")
    pprint(rejected, sort_dicts=False)
    if config.LOAD_INTO_JMP:
        if clean:
            load_into_jmp(clean)
        else:
            print("No valid measurements to load into JMP.")
    return clean, rejected


if __name__ == "__main__":
    main()
