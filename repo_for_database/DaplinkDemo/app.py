# backend/app/main.py
"""
FastAPI wrapper around the RAG pipeline.

Expose a POST /report endpoint that:
- Accepts a JSON payload matching SAMPLE_DATA structure
- Returns a JSON response with `outline` and `report_markdown`

Run with:
    pip install fastapi uvicorn pydantic
    uvicorn backend.app.main:app --reload
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Any, Dict
import os
import rag_pipeline_example as rag

GOOGLE_API_KEY = "AIzaSyATYMuGCBKEFHZ1s5G6UQLMZZmixHt-vJk"
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

app = FastAPI(
    title="Dental Valuation API",
    description="Upload clinic JSON → receive valuation outline & full Markdown report",
    version="0.1.0",
)

class ReportRequest(BaseModel):
    data: Dict[str, Any] = Field(
        ..., description="JSON payload containing clinic valuation inputs"
    )

@app.post("/report")
async def create_report(req: ReportRequest):
    payload = req.data

    # Allow LLM to auto‑generate SWOT if the user omitted it
    payload.setdefault(
        "SWOT", {"Strengths": [], "Weaknesses": [], "Opportunities": [], "Threats": []}
    )

    try:
        outline = rag.generate_outline(payload)
        report_md = rag.generate_full_report(outline, payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"outline": outline, "report_markdown": report_md}
