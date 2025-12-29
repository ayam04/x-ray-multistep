import json
import os
from pathlib import Path
from typing import Optional
from .models import XRayTrace


class TraceStorage:
    def __init__(self, storage_path: str = "./traces"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def save(self, trace: XRayTrace) -> str:
        filepath = self.storage_path / f"{trace.trace_id}.json"
        with open(filepath, "w") as f:
            json.dump(trace.model_dump(mode="json"), f, indent=2, default=str)
        return str(filepath)

    def get(self, trace_id: str) -> Optional[XRayTrace]:
        filepath = self.storage_path / f"{trace_id}.json"
        if not filepath.exists():
            return None
        with open(filepath) as f:
            data = json.load(f)
        return XRayTrace(**data)

    def list_traces(self, limit: int = 100) -> list[dict]:
        traces = []
        files = sorted(self.storage_path.glob("*.json"), key=os.path.getmtime, reverse=True)
        
        for filepath in files[:limit]:
            try:
                with open(filepath) as f:
                    data = json.load(f)
                trace = XRayTrace(**data)
                traces.append(trace.get_summary())
            except Exception:
                continue
        
        return traces

    def delete(self, trace_id: str) -> bool:
        filepath = self.storage_path / f"{trace_id}.json"
        if filepath.exists():
            filepath.unlink()
            return True
        return False
