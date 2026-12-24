
import os
import sqlite3
from pathlib import Path
import json

from dotenv import load_dotenv
from langchain_sarvam import ChatSarvam
from langchain_core.callbacks import BaseCallbackHandler
from langgraph.prebuilt import create_react_agent

from tools.agent_tools import AGENT_TOOLS

load_dotenv()

DB_PATH = Path(__file__).resolve().parents[1] / "quality.db"

api_key = os.getenv("SARVAM_API_KEY")
model_name = os.getenv("SARVAM_MODEL", "sarvam-105b")

if not api_key:
    raise ValueError("SARVAM_API_KEY not found in .env")


class ToolLoggingCallback(BaseCallbackHandler):

    def __init__(self, user_query):
        self.user_query = user_query
        self.log_ids = {}

    def on_tool_start(
        self, serialized, input_str, *,
        run_id, parent_run_id=None, **kwargs
    ):
        tool_name = kwargs.get("name") or serialized.get("name", "unknown")

        conn = sqlite3.connect(DB_PATH)
        try:
            cursor = conn.execute(
                """
                INSERT INTO agent_logs
                (user_query, tool_name, execution_status, tool_input)
                VALUES (?, ?, ?, ?)
                """,
                (self.user_query, tool_name, "running", str(input_str))
            )
            self.log_ids[str(run_id)] = cursor.lastrowid
            conn.commit()
        finally:
            conn.close()

    def on_tool_end(self, output, *, run_id, **kwargs):
        try:
            clean_output = output.model_dump_json()
        except AttributeError:
            clean_output = json.dumps(output, default=str)

        self.update_status(run_id, "success", clean_output)

    def on_tool_error(self, error, *, run_id, **kwargs):
        self.update_status(run_id, "failed", str(error))

    def update_status(self, run_id, status, output):
        log_id = self.log_ids.get(str(run_id))

        if log_id is None:
            return

        conn = sqlite3.connect(DB_PATH)
        try:
            conn.execute(
                """
                UPDATE agent_logs
                SET execution_status = ?, tool_output = ?
                WHERE log_id = ?
                """,
                (status, output, log_id)
            )
            conn.commit()
        finally:
            conn.close()

llm = ChatSarvam(
    model=model_name,
    api_key=api_key,
    temperature=0,
)

SYSTEM_PROMPT = """
You are a Quality Incident Investigation Agent for manufacturing.

Your responsibilities:
1. Understand the user's quality incident question.
2. Identify the gauge ID.
3. Use the available tools to investigate.
4. Explain findings using actual tool results.
5. Never invent gauge, inspection, or batch information.
6. Clearly identify potentially affected batches.
7. Recommend quality-team review before final product decisions.
8. Explain that demo records are simulated when relevant.

Be clear, professional, and concise.
"""

agent = create_react_agent(
    model=llm,
    tools=AGENT_TOOLS,
    prompt=SYSTEM_PROMPT,
)


def run_agent(user_query: str) -> str:
    callback = ToolLoggingCallback(user_query)

    response = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": user_query}
            ]
        },
        config={"callbacks": [callback]}
    )

    return response["messages"][-1].content
