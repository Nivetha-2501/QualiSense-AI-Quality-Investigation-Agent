
import re
import sqlite3
from pathlib import Path

from tools.gauge_history import search_gauge_history
from tools.batch_impact import analyze_batch_impact
from tools.risk_assessment import assess_risk
from tools.report_generator import generate_investigation_report

DB_PATH = Path(__file__).resolve().parent / "quality.db"


class QualityIncidentAgent:

    def __init__(self):
        self.tools = {
            "gauge_history": search_gauge_history,
            "batch_impact": analyze_batch_impact,
            "risk_assessment": assess_risk,
            "report_generator": generate_investigation_report
        }

    def extract_gauge_id(self, message):
        match = re.search(r"\bG\d{3}\b", message.upper())
        return match.group(0) if match else None

    def save_log(self, user_query, tool_name, status):
        conn = sqlite3.connect(DB_PATH)

        try:
            conn.execute("""
                INSERT INTO agent_logs
                (user_query, tool_name, execution_status)
                VALUES (?, ?, ?)
            """, (user_query, tool_name, status))

            conn.commit()

        finally:
            conn.close()

    def run(self, message):

        gauge_id = self.extract_gauge_id(message)

        if not gauge_id:
            return {
                "status": "error",
                "message": "Please provide a valid gauge ID, e.g. G001."
            }

        message_lower = message.lower()

        if any(word in message_lower for word in [
            "report", "investigation report", "generate report"
        ]):
            tool = "report_generator"

        elif any(word in message_lower for word in [
            "risk", "severity", "high risk"
        ]):
            tool = "risk_assessment"

        elif any(word in message_lower for word in [
            "batch", "impact", "affected"
        ]):
            tool = "batch_impact"

        else:
            tool = "gauge_history"

        print(f"\nAgent selected tool: {tool}")

        try:
            result = self.tools[tool](gauge_id)

            status = result.get("status", "unknown")
            self.save_log(message, tool, status)

            return {
                "status": status,
                "agent": "Quality Incident Investigation Agent",
                "selected_tool": tool,
                "result": result
            }

        except Exception as error:
            self.save_log(message, tool, "error")

            return {
                "status": "error",
                "message": str(error)
            }


if __name__ == "__main__":

    agent = QualityIncidentAgent()

    print("QUALITY INCIDENT INVESTIGATION AGENT")
    print("Type exit to stop.")

    while True:
        user_input = input("\nYou: ")

        if user_input.lower() == "exit":
            print("Agent stopped.")
            break

        response = agent.run(user_input)

        print("\nAgent Response:")
        print(response)
