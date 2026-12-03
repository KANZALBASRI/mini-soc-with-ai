"""
alert_analysis.py — Mini-SOC Intelligent AI module

Top-level pipeline: raw Wazuh alert export -> preprocessing -> risk scoring -> human-readable
recommendations and a summary report. This is the entry point referenced in the project README under
"AI Analysis"; run it after a test-event generation pass
(scripts/generate-test-events.sh) to analyze the resulting alerts.

Usage:
    python ai-module/analysis/alert_analysis.py path/to/raw_alerts.jsonl \
        --output-dir ai-module/data/

Outputs (written to --output-dir):
    cleaned_alerts.csv     — flattened alert data (from preprocessing.py)
    scored_alerts.csv      — alerts with risk_score / risk_category (from detection.py)
    source_summary.csv     — per-source-IP aggregation
    analysis_report.md     — human-readable summary with recommendations, for results/evaluation.md
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1] / "preprocessing"))
sys.path.append(str(Path(__file__).resolve().parents[1] / "detection"))

from preprocessing import preprocess          # noqa: E402
from detection import score_alerts, summarize_by_source  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

RECOMMENDATIONS = {
    "Critical": (
        "Investigate immediately. If Active Response did not already block the source IP, consider "
        "manual containment (see wazuh/active-response/configuration.md) and review the full alert "
        "context on the dashboard."
    ),
    "High": (
        "Review promptly. Confirm whether this matches an expected lab test run or an unplanned event, "
        "and check whether the correlated/frequency rule for this scenario has fired."
    ),
    "Medium": (
        "Monitor. Likely an early-stage or low-volume scan/attempt; watch for escalation into a "
        "High/Critical correlated alert from the same source."
    ),
    "Low": (
        "No immediate action expected. Useful mainly as background context or for tuning rule "
        "thresholds if it occurs frequently."
    ),
}


def build_report(scored_df: pd.DataFrame, source_summary: pd.DataFrame) -> str:
    lines = ["# AI Alert Analysis Report", ""]
    lines.append(f"Total alerts analyzed: **{len(scored_df)}**")
    lines.append("")

    if scored_df.empty:
        lines.append("No alerts were available to analyze.")
        return "\n".join(lines)

    lines.append("## Risk category breakdown")
    lines.append("")
    counts = scored_df["risk_category"].value_counts()
    for category in ("Critical", "High", "Medium", "Low"):
        lines.append(f"- {category}: {int(counts.get(category, 0))}")
    lines.append("")

    lines.append("## Top source IPs by risk")
    lines.append("")
    if source_summary.empty:
        lines.append("No source IP information was present in the alerts.")
    else:
        lines.append("| Source IP | Alert count | Max risk score | Category |")
        lines.append("|---|---|---|---|")
        for _, row in source_summary.head(10).iterrows():
            lines.append(
                f"| {row['src_ip']} | {int(row['alert_count'])} | "
                f"{row['max_risk_score']:.2f} | {row['top_category']} |"
            )
    lines.append("")

    lines.append("## Recommendations by category")
    lines.append("")
    for category, rec in RECOMMENDATIONS.items():
        lines.append(f"**{category}:** {rec}")
        lines.append("")

    lines.append("## Highest-risk individual alerts")
    lines.append("")
    top_alerts = scored_df.sort_values("risk_score", ascending=False).head(10)
    lines.append("| Timestamp | Agent | Src IP | Rule ID | Risk score | Category | Description |")
    lines.append("|---|---|---|---|---|---|---|")
    for _, row in top_alerts.iterrows():
        lines.append(
            f"| {row['timestamp']} | {row['agent_name']} | {row['src_ip']} | "
            f"{row['rule_id']} | {row['risk_score']:.2f} | {row['risk_category']} | "
            f"{row['rule_description']} |"
        )
    lines.append("")

    lines.append(
        "> **Note:** Risk scores come from a rule-based heuristic (see ai-module/detection/detection.py), "
        "not a trained machine-learning model. Treat this report as decision support, not a final verdict."
    )

    return "\n".join(lines)


def run_pipeline(input_path: str, output_dir: str) -> None:
    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)

    cleaned_path = output_dir_path / "cleaned_alerts.csv"
    scored_path = output_dir_path / "scored_alerts.csv"
    summary_path = output_dir_path / "source_summary.csv"
    report_path = output_dir_path / "analysis_report.md"

    logger.info("Step 1/3: preprocessing raw alerts from %s", input_path)
    cleaned_df = preprocess(input_path, cleaned_path)

    logger.info("Step 2/3: scoring %d alerts for risk", len(cleaned_df))
    scored_df = score_alerts(cleaned_df)
    scored_df.to_csv(scored_path, index=False)

    source_summary = summarize_by_source(scored_df)
    source_summary.to_csv(summary_path, index=False)

    logger.info("Step 3/3: building analysis report")
    report_text = build_report(scored_df, source_summary)
    report_path.write_text(report_text, encoding="utf-8")

    logger.info("Done. Outputs written to %s", output_dir_path)
    print(f"\nAnalysis report: {report_path}\n")
    print(report_text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run the full AI alert-analysis pipeline on a raw Wazuh alert export."
    )
    parser.add_argument("input", help="Path to raw alerts JSON-lines export")
    parser.add_argument("--output-dir", default="ai-module/data", help="Directory for output files")
    args = parser.parse_args()

    run_pipeline(args.input, args.output_dir)
