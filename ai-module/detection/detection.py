"""
detection.py — Mini-SOC Intelligent AI module

Risk scoring for preprocessed Wazuh alerts (output of ai-module/preprocessing/preprocessing.py).

Status / honesty note: this is a RULE-BASED heuristic baseline, not a trained machine-learning
classifier. It combines the Wazuh rule level with a small set of known high-risk rule groups for this
lab's three attack scenarios (port scan, web scan, brute force) and a simple repeat-offender boost for
source IPs seen multiple times. Per docs/architecture/architecture.md, this must not be described as an
operational AI detector until a real model has been trained and evaluated on labeled data — the
`train_isolation_forest` function below is an optional, clearly-separated starting point for that next
step, using unsupervised anomaly detection since labeled attack data is scarce in a small lab.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Rule groups from wazuh/rules/custom-rules.xml treated as higher-confidence attack signals.
HIGH_RISK_GROUPS = {
    "port_scan": 2.0,
    "web_scan": 2.0,
    "brute_force": 3.0,
    "active_response_candidate": 4.0,
}

RISK_BANDS = (
    (0, 3, "Low"),
    (3, 7, "Medium"),
    (7, 12, "High"),
    (12, float("inf"), "Critical"),
)


@dataclass
class RiskConfig:
    repeat_offender_threshold: int = 3   # distinct alerts from the same src_ip in the dataset
    repeat_offender_boost: float = 2.0


def _group_score(rule_groups: str) -> float:
    if not rule_groups:
        return 0.0
    groups = set(rule_groups.split(","))
    return sum(weight for group, weight in HIGH_RISK_GROUPS.items() if group in groups)


def _risk_category(score: float) -> str:
    for low, high, label in RISK_BANDS:
        if low <= score < high:
            return label
    return "Critical"


def score_alerts(df: pd.DataFrame, config: RiskConfig | None = None) -> pd.DataFrame:
    """Add rule-based risk_score and risk_category columns to a preprocessed alert DataFrame."""
    if df.empty:
        return df.assign(risk_score=pd.Series(dtype=float), risk_category=pd.Series(dtype=str))

    config = config or RiskConfig()
    out = df.copy()

    # Base score from Wazuh's own rule level (0-15 scale), scaled down to blend with the boosts below.
    base_score = out["rule_level"].astype(float) * 0.6

    # Additional score from known high-risk rule groups for this lab's scenarios.
    group_score = out["rule_groups"].fillna("").apply(_group_score)

    # Repeat-offender boost: source IPs responsible for several alerts in this batch score higher,
    # since a single scan/brute-force run typically produces many correlated alerts from one IP.
    src_counts = out["src_ip"].replace("", np.nan).value_counts()
    repeat_boost = out["src_ip"].apply(
        lambda ip: config.repeat_offender_boost
        if ip and src_counts.get(ip, 0) >= config.repeat_offender_threshold
        else 0.0
    )

    out["risk_score"] = (base_score + group_score + repeat_boost).round(2)
    out["risk_category"] = out["risk_score"].apply(_risk_category)
    return out


def summarize_by_source(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate scored alerts by source IP — useful for a per-attacker view on the dashboard/report."""
    if df.empty or "src_ip" not in df.columns:
        return pd.DataFrame(columns=["src_ip", "alert_count", "max_risk_score", "top_category"])

    scored = df[df["src_ip"] != ""]
    if scored.empty:
        return pd.DataFrame(columns=["src_ip", "alert_count", "max_risk_score", "top_category"])

    grouped = scored.groupby("src_ip").agg(
        alert_count=("risk_score", "count"),
        max_risk_score=("risk_score", "max"),
    ).reset_index()
    grouped["top_category"] = grouped["max_risk_score"].apply(_risk_category)
    return grouped.sort_values("max_risk_score", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Optional future extension: unsupervised anomaly scoring.
# Not wired into the default pipeline (alert_analysis.py uses score_alerts above). Provided as a
# documented starting point for the "Advanced Machine Learning models for anomaly detection" item in
# the project README's Future Improvements section.
# ---------------------------------------------------------------------------

def train_isolation_forest(df: pd.DataFrame, contamination: float = 0.1):
    """
    Fit an IsolationForest on simple numeric features (rule_level, full_log_length) to flag
    statistically unusual alerts. This is unsupervised and untrained/unevaluated against real labeled
    incidents — treat its output as an exploratory signal only, not a validated detector, until it has
    been evaluated against the ground truth captured in results/evaluation.md.
    """
    from sklearn.ensemble import IsolationForest

    if df.empty:
        raise ValueError("Cannot train on an empty DataFrame.")

    features = df[["rule_level", "full_log_length"]].fillna(0)
    model = IsolationForest(contamination=contamination, random_state=42)
    model.fit(features)
    logger.info("IsolationForest fitted on %d rows (exploratory, not evaluated).", len(features))
    return model


if __name__ == "__main__":
    import argparse

    parser_cli = argparse.ArgumentParser(description="Score preprocessed alerts for risk.")
    parser_cli.add_argument("input_csv", help="Cleaned alerts CSV from preprocessing.py")
    parser_cli.add_argument("-o", "--output", default="ai-module/data/scored_alerts.csv")
    args = parser_cli.parse_args()

    alerts_df = pd.read_csv(args.input_csv)
    scored_df = score_alerts(alerts_df)
    scored_df.to_csv(args.output, index=False)
    logger.info("Wrote scored alerts to %s", args.output)
