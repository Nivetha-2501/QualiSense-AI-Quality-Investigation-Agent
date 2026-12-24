# QualiSense – AI Quality Incident Investigation & Resolution Agent

## Project Overview

QualiSense is an AI-powered quality management system designed to investigate manufacturing quality incidents.

It uses a Sarvam Large Language Model (LLM), LangGraph, Python tools, and SQLite to analyze gauge inspection records, identify potentially affected production batches, assess risk levels, and generate investigation reports.

## Key Features

- **AI Investigation:** Ask questions about manufacturing quality incidents using natural language.
- **Gauge History Analysis:** Retrieve gauge details and inspection records.
- **Batch Impact Analysis:** Identify potentially affected production batches.
- **Risk Assessment:** Evaluate incident risk levels.
- **Investigation Reports:** Generate detailed quality investigation reports.
- **PDF Export:** Download investigation reports as PDF files.
- **Dashboard:** View quality statistics, inspection trends, incidents, and activity logs.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| AI Model | Sarvam AI |
| Agent Framework | LangGraph |
| Database | SQLite |
| PDF Generation | ReportLab |
| Charts | Recharts |

## System Architecture

1. User submits a quality investigation query through the React dashboard.
2. FastAPI receives the query.
3. LangGraph orchestrates the AI investigation workflow.
4. Sarvam LLM interprets the query and coordinates the available Python tools.
5. Python tools retrieve and analyze SQLite records.
6. Investigation findings are returned to the frontend.
7. Reports can be generated and downloaded as PDF files.

## Investigation Workflow

- Gauge History Retrieval
- Inspection Record Analysis
- Potential Batch Impact Identification
- Risk Assessment
- Corrective and Preventive Action Recommendations
- Investigation Report Generation

## Dataset

The project includes:

- Simulated gauge, inspection, and production batch records for demonstration.
- The public SECOM manufacturing dataset from the UCI Machine Learning Repository.

These are separate data sources and are used for different demonstration purposes.

## Project Structure

quality-incident-agent/
├── backend/
│   ├── app/
│   │   └── main.py
│   ├── tools/
│   │   ├── agent_graph.py
│   │   ├── agent_tools.py
│   │   ├── gauge_history.py
│   │   ├── batch_impact.py
│   │   ├── risk_assessment.py
│   │   ├── report_generator.py
│   │   └── pdf_generator.py
│   ├── data/
│   │   └── secom/
│   ├── agent.py
│   ├── database.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md