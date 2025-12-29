import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from xray.storage import TraceStorage

app = FastAPI(title="X-Ray API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

storage = TraceStorage("./traces")


@app.get("/api/traces")
def list_traces(limit: int = 100):
    return storage.list_traces(limit)


@app.get("/api/traces/{trace_id}")
def get_trace(trace_id: str):
    trace = storage.get(trace_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace.model_dump(mode="json")


@app.get("/api/traces/{trace_id}/steps/{step_index}")
def get_step(trace_id: str, step_index: int):
    trace = storage.get(trace_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    if step_index < 0 or step_index >= len(trace.steps):
        raise HTTPException(status_code=404, detail="Step not found")
    return trace.steps[step_index].model_dump(mode="json")


@app.delete("/api/traces/{trace_id}")
def delete_trace(trace_id: str):
    if storage.delete(trace_id):
        return {"status": "deleted"}
    raise HTTPException(status_code=404, detail="Trace not found")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
