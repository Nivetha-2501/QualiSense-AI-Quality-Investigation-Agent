import sys
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from tools.gauge_history import search_gauge_history
from tools.batch_impact import analyze_batch_impact
from tools.risk_assessment import assess_risk


def generate_investigation_report(gauge_id: str):

    gauge_result = search_gauge_history(gauge_id)
    impact_result = analyze_batch_impact(gauge_id)
    risk_result = assess_risk(gauge_id)

    if gauge_result["status"] != "success":
        return {"status": "error", "message": "Gauge not found"}

    if impact_result["status"] != "success":
        return {"status": "error", "message": "No inspection records found"}

    gauge = gauge_result["gauge"]
    risk = risk_result
    records = impact_result["inspection_records"]

    failed = risk["failed_inspections"]
    total = risk["total_inspections"]
    batches = impact_result["batches"]

    recommendations = [
        "Keep the gauge on hold until calibration and verification are completed.",
        "Review the inspection records associated with this gauge.",
        "Trace the potentially affected production batches.",
        "Perform independent re-inspection where required.",
        "Document corrective and preventive actions (CAPA).",
        "Obtain quality manager approval before final product disposition."
    ]

    if risk["risk_level"] == "HIGH":
        recommendations.insert(
            0,
            "Escalate this incident to the quality manager immediately."
        )

    inspection_table = """
| Inspection ID | Date | Batch | Product | Measured | Reference | Result | Status |
|---|---|---|---|---:|---:|---|---|
"""

    for record in records:
        inspection_table += (
            f"| {record['inspection_id']} "
            f"| {record['inspection_date']} "
            f"| {record['batch_id']} "
            f"| {record['product_name']} "
            f"| {record['measured_value']} "
            f"| {record['reference_value']} "
            f"| {record['result']} "
            f"| {record['production_status']} |\n"
        )

    report = f"""
# QUALITY INCIDENT INVESTIGATION REPORT

## 1. Incident Overview

- Report ID: QIR-{gauge_id.upper()}-{datetime.now().strftime('%Y%m%d%H%M%S')}
- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- Gauge ID: {gauge_id.upper()}
- Gauge Name: {gauge['gauge_name']}
- Gauge Status: {gauge['status']}

## 2. Inspection Analysis

- Total Inspections: {total}
- Failed Inspections: {failed}
- Passed Inspections: {total - failed}
- Potentially Affected Batches: {len(batches)}

## 3. Risk Assessment

- Risk Level: {risk['risk_level']}
- Quality Review Required: {risk['requires_quality_review']}

## 4. Potentially Affected Batches

{chr(10).join('- ' + batch for batch in batches)}

## 5. Detailed Inspection Records

{inspection_table}

## 6. Recommended Corrective and Preventive Actions

{chr(10).join(f'{i}. {item}' for i, item in enumerate(recommendations, 1))}

## 7. Investigation Conclusion

The gauge has been flagged for investigation based on its recorded
status and associated inspection results.

The identified batches are potentially affected and require
quality team review. This report does not confirm that any product
is defective.

## 8. Data Disclaimer

This demonstration uses simulated gauge, inspection and batch
records alongside the public SECOM manufacturing dataset.
The findings are for demonstration purposes and require
verification against actual manufacturing records.
"""

    reports_dir = BASE_DIR / "reports"
    reports_dir.mkdir(exist_ok=True)

    filename = f"investigation_{gauge_id.upper()}.md"
    report_path = reports_dir / filename

    report_path.write_text(report.strip(), encoding="utf-8")

    return {
        "status": "success",
        "gauge_id": gauge_id.upper(),
        "risk_level": risk["risk_level"],
        "report_path": str(report_path),
        "report": report
    }


if __name__ == "__main__":
    result = generate_investigation_report("G001")

    print("Report status:", result["status"])
    print("Gauge:", result["gauge_id"])
    print("Risk:", result["risk_level"])
    print("Report saved at:", result["report_path"])
