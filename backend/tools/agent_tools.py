import json

from langchain_core.tools import tool

from tools.gauge_history import search_gauge_history
from tools.batch_impact import analyze_batch_impact
from tools.risk_assessment import assess_risk
from tools.report_generator import generate_investigation_report
from tools.pdf_generator import generate_pdf_report


@tool
def gauge_history_tool(gauge_id: str) -> str:
    """Retrieve gauge details, calibration history and current status."""
    result = search_gauge_history(gauge_id)
    return json.dumps(result, default=str, indent=2)


@tool
def batch_impact_tool(gauge_id: str) -> str:
    """Identify potentially affected production batches linked to a gauge."""
    result = analyze_batch_impact(gauge_id)
    return json.dumps(result, default=str, indent=2)


@tool
def risk_assessment_tool(gauge_id: str) -> str:
    """Assess the quality incident risk for a specific gauge."""
    result = assess_risk(gauge_id)
    return json.dumps(result, default=str, indent=2)


@tool
def investigation_report_tool(gauge_id: str) -> str:
    """Generate a complete investigation report for a gauge incident."""
    result = generate_investigation_report(gauge_id)
    return json.dumps(result, default=str, indent=2)
@tool
def pdf_investigation_report_tool(gauge_id: str) -> str:
    """Generate a PDF investigation report for a gauge incident."""

    report_result = generate_investigation_report(gauge_id)

    if report_result["status"] != "success":
        return json.dumps(report_result, default=str, indent=2)

    pdf_result = generate_pdf_report(gauge_id)

    return json.dumps({
        "status": pdf_result["status"],
        "gauge_id": gauge_id.upper(),
        "pdf_path": pdf_result.get("pdf_path"),
        "message": "PDF investigation report generated successfully."
    }, default=str, indent=2)


AGENT_TOOLS = [
    gauge_history_tool,
    batch_impact_tool,
    risk_assessment_tool,
    investigation_report_tool,
    pdf_investigation_report_tool,
]