"""Normalize both libraries' outputs to (timestamp, value) rows and compare."""

import math

MATCH = "MATCH"
MISMATCH = "MISMATCH"
CORTEX_ERROR = "CORTEX_ERROR"
TOOLKIT_ERROR = "TOOLKIT_ERROR"
SKIPPED = "SKIPPED"


def normalize(result):
    """
    Coerce a feature result into a list of {"timestamp": int|None, "value": ...}.

    Handles: cortex decorator dicts ({'timestamp','duration','data':[rows]}),
    bare {'timestamp','value'} dicts, toolkit DataFrames, scalars, None.
    """
    # pandas DataFrame (toolkit)
    try:
        import pandas as pd

        if isinstance(result, pd.DataFrame):
            if result.empty:
                return []
            cols = list(result.columns)
            value_col = (
                "value"
                if "value" in cols
                else next(
                    (c for c in cols if c not in ("timestamp", "id", "datetime", "source")), None
                )
            )
            rows = []
            for rec in result.to_dict("records"):
                rows.append({"timestamp": rec.get("timestamp"), "value": rec.get(value_col)})
            return rows
        if isinstance(result, pd.Series):
            return [{"timestamp": None, "value": v} for v in result.tolist()]
    except ImportError:
        pass

    if result is None:
        return []
    if isinstance(result, dict):
        if "data" in result and isinstance(result["data"], list):
            return [normalize_row(r) for r in result["data"]]
        if "value" in result:
            return [normalize_row(result)]
        return [{"timestamp": result.get("timestamp"), "value": result}]
    if isinstance(result, list):
        return [normalize_row(r) for r in result]
    # bare scalar
    return [{"timestamp": None, "value": result}]


def normalize_row(row):
    if isinstance(row, dict):
        ts = row.get("timestamp")
        if "value" in row:
            return {"timestamp": ts, "value": row["value"]}
        others = {k: v for k, v in row.items() if k != "timestamp"}
        val = next(iter(others.values())) if len(others) == 1 else others
        return {"timestamp": ts, "value": val}
    return {"timestamp": None, "value": row}


def _is_nan(v):
    return isinstance(v, float) and math.isnan(v)


def _empty(rows):
    return all(r["value"] is None or _is_nan(r["value"]) for r in rows) if rows else True


def values_match(a, b, tolerance):
    if a is None and b is None:
        return True
    if _is_nan(a) and _is_nan(b):
        return True
    if (a is None or _is_nan(a)) != (b is None or _is_nan(b)):
        # one-sided emptiness: treat None vs 0 as a real difference to surface
        return False
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        kind = tolerance.get("kind", "exact")
        if kind == "exact":
            return a == b
        if kind == "abs":
            return abs(a - b) <= tolerance["value"]
        if kind == "rel":
            scale = max(abs(a), abs(b), 1e-12)
            return abs(a - b) / scale <= tolerance["value"]
    return a == b


def compare(cortex_rows, toolkit_rows, tolerance):
    """Return (status, detail_string)."""
    if _empty(cortex_rows) and _empty(toolkit_rows):
        return MATCH, "both empty"

    c_map = {r["timestamp"]: r["value"] for r in cortex_rows}
    t_map = {r["timestamp"]: r["value"] for r in toolkit_rows}

    # If either side lacks timestamps (scalar result), compare value sets.
    if None in c_map or None in t_map:
        c_vals = sorted((r["value"] for r in cortex_rows if r["value"] is not None), key=str)
        t_vals = sorted((r["value"] for r in toolkit_rows if r["value"] is not None), key=str)
        if len(c_vals) == len(t_vals) and all(
            values_match(a, b, tolerance) for a, b in zip(c_vals, t_vals)
        ):
            return MATCH, f"{len(c_vals)} value(s), no timestamps to align"
        return MISMATCH, f"cortex={c_vals[:4]} toolkit={t_vals[:4]}"

    diffs = []
    for ts in sorted(set(c_map) | set(t_map)):
        if ts not in c_map:
            diffs.append(f"ts {ts}: missing in cortex (toolkit={t_map[ts]})")
        elif ts not in t_map:
            diffs.append(f"ts {ts}: missing in toolkit (cortex={c_map[ts]})")
        elif not values_match(c_map[ts], t_map[ts], tolerance):
            diffs.append(f"ts {ts}: cortex={c_map[ts]} toolkit={t_map[ts]}")
    if not diffs:
        return MATCH, f"{len(c_map)} window(s)"
    return MISMATCH, "; ".join(diffs[:5]) + (f" (+{len(diffs)-5} more)" if len(diffs) > 5 else "")
