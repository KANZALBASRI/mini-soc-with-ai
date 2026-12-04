"""
preprocessing.py — Mini-SOC Intelligent AI module

Loads a raw Wazuh alert export (JSON, one alert object per line — the format produced by
`cat alerts.json` from the Wazuh indexer, or by `GET /alerts` on the Wazuh server API) and converts it
into a flat, cleaned pandas DataFrame ready for the detection module.

This module does not connect to Wazuh itself; it expects a file already exported by the analyst
(see README.md for how to produce one). Keeping ingestion decoupled from the live API keeps the AI
module easy to test offline with sample data in ai-module/data/.

Expected raw alert shape (fields actually used from each JSON object):
{
  "timestamp": "2024-05-01T12:34:56.000+0000",
  "rule": {"id": "100040", "level": 10, "description": "...", "groups": ["mini_soc", "brute_force"]},
  "agent": {"id": "001", "name": "victime", "ip": "192.168.122.20"},
  "data": {"srcip": "192.168.122.198"},          # not always present
  "full_log": "..."                             # raw log line, not always present
}
Alerts missing required fields are dropped and counted, not silently ignored.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from dateutil import parser as date_parser

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

REQUIRED_FIELDS = ("timestamp", "rule")


@dataclass
class LoadReport:
    total_lines: int
    parsed: int
    dropped_invalid_json: int
    dropped_missing_fields: int


def _safe_get(d: dict, path: list[str], default=None):
    """Walk a nested dict by key path, returning default if any key is missing."""
    cur = d
    for key in path:
        if not isinstance(cur, dict) or key not in cur:
            return default
        cur = cur[key]
    return cur


def load_raw_alerts(path: str | Path) -> tuple[list[dict], LoadReport]:
    """Read a JSON-lines alert export and return (records, report)."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Alert export not found: {path}")

    total = 0
    parsed_records: list[dict] = []
    dropped_json = 0
    dropped_fields = 0

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                dropped_json += 1
                continue

            if not all(_safe_get(obj, [field.split(".")[0]]) is not None for field in REQUIRED_FIELDS):
                dropped_fields += 1
                continue

            parsed_records.append(obj)

    report = LoadReport(
        total_lines=total,
        parsed=len(parsed_records),
        dropped_invalid_json=dropped_json,
        dropped_missing_fields=dropped_fields,
    )
    logger.info(
        "Loaded %d/%d alert lines (dropped %d invalid JSON, %d missing required fields)",
        report.parsed, report.total_lines, report.dropped_invalid_json, report.dropped_missing_fields,
    )
    return parsed_records, report


def flatten_alerts(records: list[dict]) -> pd.DataFrame:
    """Flatten raw alert dicts into a tabular DataFrame with the fields the detection module needs."""
    rows = []
    for obj in records:
        ts_raw = obj.get("timestamp")
        try:
            timestamp = date_parser.isoparse(ts_raw) if ts_raw else None
        except (ValueError, TypeError):
            timestamp = None

        full_log = obj.get("full_log", "") or ""

        rows.append({
            "timestamp": timestamp,
            "rule_id": _safe_get(obj, ["rule", "id"]),
            "rule_level": _safe_get(obj, ["rule", "level"], 0),
            "rule_description": _safe_get(obj, ["rule", "description"], ""),
            "rule_groups": ",".join(_safe_get(obj, ["rule", "groups"], []) or []),
            "agent_name": _safe_get(obj, ["agent", "name"], "unknown"),
            "agent_ip": _safe_get(obj, ["agent", "ip"], ""),
            "src_ip": _safe_get(obj, ["data", "srcip"], ""),
            "full_log_length": len(full_log),
            "full_log_excerpt": full_log[:200],
        })

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    # Basic cleaning
    df["rule_level"] = pd.to_numeric(df["rule_level"], errors="coerce").fillna(0).astype(int)
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp").reset_index(drop=True)
    return df


def preprocess(input_path: str | Path, output_path: str | Path | None = None) -> pd.DataFrame:
    """End-to-end: load raw export, flatten, optionally write a cleaned CSV, return the DataFrame."""
    records, report = load_raw_alerts(input_path)
    df = flatten_alerts(records)

    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        logger.info("Wrote cleaned alert data to %s (%d rows)", output_path, len(df))

    return df


if __name__ == "__main__":
    import argparse

    parser_cli = argparse.ArgumentParser(description="Preprocess a raw Wazuh alert export.")
    parser_cli.add_argument("input", help="Path to raw alerts JSON-lines file")
    parser_cli.add_argument(
        "-o", "--output", default="ai-module/data/cleaned_alerts.csv",
        help="Path to write cleaned CSV (default: ai-module/data/cleaned_alerts.csv)",
    )
    args = parser_cli.parse_args()

    preprocess(args.input, args.output)
