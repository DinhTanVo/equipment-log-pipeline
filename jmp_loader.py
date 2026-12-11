"""Optional handoff. Run inside JMP's Python environment."""


def load_into_jmp(rows):
    if not rows:
        raise ValueError("No valid measurements to load.")
    try:
        import jmp
    except ImportError as exc:
        raise RuntimeError("Run the JMP handoff inside JMP's Python environment.") from exc
    table = jmp.DataTable("Validated equipment measurements", len(rows))
    for name in rows[0]:
        numeric = name == "value"
        table.new_column(
            name,
            jmp.DataType.Numeric if numeric else jmp.DataType.Character,
            jmp.ModelingType.Continuous if numeric else jmp.ModelingType.Nominal,
        )
        table[name] = [row[name] for row in rows]
    return table
