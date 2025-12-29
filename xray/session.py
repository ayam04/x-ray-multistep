from typing import Any, Optional
from datetime import datetime
import time
from contextlib import contextmanager

from .models import XRayTrace, XRayStep, StepEvaluation, FilterResult
from .storage import TraceStorage


class XRaySession:
    def __init__(self, name: str, storage_path: str = "./traces"):
        self.trace = XRayTrace(name=name)
        self.storage = TraceStorage(storage_path)
        self._current_step: Optional[XRayStep] = None
        self._step_start_time: Optional[float] = None

    def __enter__(self) -> "XRaySession":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type:
            self.trace.status = "failed"
            self.trace.metadata["error"] = str(exc_val)
        self.storage.save(self.trace)

    def start_step(self, name: str, input_data: dict[str, Any] = None) -> None:
        if self._current_step:
            self._finalize_current_step()
        
        self._current_step = XRayStep(
            name=name,
            input=input_data or {},
            timestamp=datetime.utcnow()
        )
        self._step_start_time = time.perf_counter()

    def set_output(self, output: dict[str, Any]) -> None:
        if self._current_step:
            self._current_step.output = output

    def set_reasoning(self, reasoning: str) -> None:
        if self._current_step:
            self._current_step.reasoning = reasoning

    def set_filters(self, filters: dict[str, Any]) -> None:
        if self._current_step:
            self._current_step.filters_applied = filters

    def add_evaluation(
        self,
        id: str,
        label: str,
        metrics: dict[str, Any] = None,
        filter_results: dict[str, dict] = None,
        qualified: bool = True
    ) -> None:
        if not self._current_step:
            return
        
        parsed_filters = {}
        if filter_results:
            for k, v in filter_results.items():
                parsed_filters[k] = FilterResult(**v)
        
        evaluation = StepEvaluation(
            id=id,
            label=label,
            metrics=metrics or {},
            filter_results=parsed_filters,
            qualified=qualified
        )
        self._current_step.evaluations.append(evaluation)

    def end_step(self) -> None:
        self._finalize_current_step()

    def _finalize_current_step(self) -> None:
        if not self._current_step:
            return
        
        if self._step_start_time:
            self._current_step.duration_ms = (time.perf_counter() - self._step_start_time) * 1000
        
        self.trace.add_step(self._current_step)
        self._current_step = None
        self._step_start_time = None

    @contextmanager
    def step(self, name: str, input_data: dict[str, Any] = None):
        self.start_step(name, input_data)
        try:
            yield self
        finally:
            self.end_step()

    def get_trace_id(self) -> str:
        return self.trace.trace_id
