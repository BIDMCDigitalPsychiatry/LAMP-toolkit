"""
Parity runner: run cortex and toolkit over the same local data, compare, report.

Usage:
    python -m parity.run --data parity/data/synthetic
    python -m parity.run --data parity/data/synthetic --features hometime,entropy
    python -m parity.run --data parity/data/synthetic --update-golden

Requires Python 3.11 (cortex's pandas pin), cortex + toolkit installed, and
dummy LAMP creds in the environment (set automatically below).
"""

import argparse
import json
import os
import sys
import traceback
from pathlib import Path

# Cortex demands credentials at import time; dummies keep it offline-happy.
os.environ.setdefault("LAMP_ACCESS_KEY", "parity")
os.environ.setdefault("LAMP_SECRET_KEY", "parity")
os.environ.setdefault("LAMP_SERVER_ADDRESS", "localhost.invalid")

from parity import compare as C  # noqa: E402
from parity.features import MS_IN_DAY, REGISTRY, resolve  # noqa: E402

HERE = Path(__file__).parent


# Window used for participants with no events, so empty-data behavior is
# exercised rather than skipped (matches the toolkit fixture era).
DEFAULT_EMPTY_WINDOW = (1_700_006_400_000, 1_700_006_400_000 + 7 * MS_IN_DAY)


def participant_window(store, participant):
    """Day-aligned [start, end) window spanning all of a participant's events."""
    stamps = [e["timestamp"] for e in store.sensor_events(participant)]
    stamps += [e["timestamp"] for e in store.activity_events(participant)]
    if not stamps:
        return DEFAULT_EMPTY_WINDOW
    start = (min(stamps) // MS_IN_DAY) * MS_IN_DAY
    end = ((max(stamps) // MS_IN_DAY) + 1) * MS_IN_DAY
    return start, end


def run_side(fn, extra, participant, start, end):
    kwargs = {"id": participant, "start": start, "end": end, "resolution": MS_IN_DAY, **extra}
    return fn(**kwargs)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--features", default=None, help="comma-separated subset")
    ap.add_argument("--participants", default=None)
    ap.add_argument("--report", default=str(HERE / "report.md"))
    ap.add_argument("--json-out", default=str(HERE / "report.json"))
    ap.add_argument("--update-golden", action="store_true")
    args = ap.parse_args(argv)

    # Import cortex FIRST (its import connects), then install the mock over it.
    import cortex  # noqa: F401

    from parity.mock_lamp import install

    store, recorder = install(args.data)

    features = args.features.split(",") if args.features else list(REGISTRY)
    participants = args.participants.split(",") if args.participants else store.participants()

    results = []
    for participant in participants:
        window = participant_window(store, participant)
        for name in features:
            spec = REGISTRY[name]
            entry = {"participant": participant, "feature": name}
            start, end = window

            cortex_rows = toolkit_rows = None
            try:
                raw = run_side(
                    resolve(spec["cortex"]), spec.get("extra_cortex", {}), participant, start, end
                )
                cortex_rows = C.normalize(raw)
            except Exception as e:
                entry.update(
                    status=C.CORTEX_ERROR,
                    detail=f"{type(e).__name__}: {e}",
                    trace=traceback.format_exc(limit=3),
                )
            if "status" not in entry:
                try:
                    raw = run_side(
                        resolve(spec["toolkit"]),
                        spec.get("extra_toolkit", {}),
                        participant,
                        start,
                        end,
                    )
                    toolkit_rows = C.normalize(raw)
                except Exception as e:
                    entry.update(
                        status=C.TOOLKIT_ERROR,
                        detail=f"{type(e).__name__}: {e}",
                        trace=traceback.format_exc(limit=3),
                    )
            if "status" not in entry:
                status, detail = C.compare(
                    cortex_rows, toolkit_rows, spec.get("tolerance", {"kind": "exact"})
                )
                entry.update(status=status, detail=detail)
            results.append(entry)
            print(f"[{participant}] {name}: {entry['status']}")

    write_reports(results, recorder, args)
    return results


def write_reports(results, recorder, args):
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1

    lines = ["# Parity Report", "", f"Data: `{args.data}`", "", "| status | count |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(counts.items())]
    lines += ["", "| participant | feature | status | detail |", "|---|---|---|---|"]
    for r in results:
        lines.append(
            f"| {r['participant']} | {r['feature']} | {r['status']} " f"| {r['detail'][:160]} |"
        )
    if recorder.set_attachment_calls:
        lines += [
            "",
            f"Blocked server-write attempts: {len(recorder.set_attachment_calls)} "
            f"(keys: {sorted({c['key'] for c in recorder.set_attachment_calls})})",
        ]
    Path(args.report).write_text("\n".join(lines) + "\n")

    slim = [{k: v for k, v in r.items() if k != "trace"} for r in results]
    Path(args.json_out).write_text(json.dumps(slim, indent=1))

    if args.update_golden:
        golden = Path(__file__).parent / "golden" / "results.json"
        golden.parent.mkdir(exist_ok=True)
        golden.write_text(json.dumps(slim, indent=1))
        print(f"golden updated: {golden}")

    print(f"\nreport: {args.report}")
    print("summary:", ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    sys.exit(0 if main() is not None else 1)
