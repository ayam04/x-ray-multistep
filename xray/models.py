from pydantic import BaseModel, Field
from typing import Any
from datetime import datetime
import uuid


class FilterResult(BaseModel):
    passed: bool
    detail: str


class StepEvaluation(BaseModel):
    id: str
    label: str
    metrics: dict[str, Any] = Field(default_factory=dict)
    filter_results: dict[str, FilterResult] = Field(default_factory=dict)
    qualified: bool = True


class XRayStep(BaseModel):
    name: str
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)
    evaluations: list[StepEvaluation] = Field(default_factory=list)
    filters_applied: dict[str, Any] = Field(default_factory=dict)
    reasoning: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    duration_ms: float = 0.0


class XRayTrace(BaseModel):
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    steps: list[XRayStep] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "completed"

    def add_step(self, step: XRayStep) -> None:
        self.steps.append(step)

    def get_summary(self) -> dict:
        return {
            "trace_id": self.trace_id,
            "name": self.name,
            "step_count": len(self.steps),
            "created_at": self.created_at.isoformat(),
            "status": self.status,
        }
