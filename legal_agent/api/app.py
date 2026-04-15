"""
FastAPI application for the Legal Contract Agent.
"""

from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import uvicorn
from pathlib import Path
from legal_agent.graph.supervisor import supervisor_graph, _default_state

app = FastAPI(title="Legal Contract Agent", version="0.1.0")


@app.post("/process-contract")
async def process_contract(file: UploadFile = File(...)):
    """
    Process a contract file through the legal agent pipeline.
    """
    # Read file
    raw_bytes = await file.read()

    # Run supervisor
    initial_state = _default_state()
    initial_state.raw_bytes = raw_bytes
    initial_state.source_filename = file.filename

    result = supervisor_graph.invoke(initial_state)

    return {"status": "processed", "result": str(result)}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)