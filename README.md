# X-Ray

A lightweight library and dashboard for debugging non-deterministic, multi-step algorithmic systems.

## Overview

X-Ray answers "**Why did the system make this decision?**" not just "What happened?"

Traditional tracing shows function calls and timing. X-Ray shows:
- Candidates at each decision point
- Filters applied and which items passed/failed (with reasons)
- Final selection logic and reasoning

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
cd dashboard && npm install
```

### 2. Run the Demo

```bash
python demo/competitor_selection.py
```

This generates a trace file in `traces/`.

### 3. Start the API Server

```bash
python -m xray.server
```

API runs at http://localhost:8000

### 4. Start the Dashboard

```bash
cd dashboard
npm run dev
```

Dashboard runs at http://localhost:3000

## Library Usage

```python
from xray import XRaySession

with XRaySession("my-pipeline") as session:
    with session.step("step_1", {"input": "data"}):
        result = do_something()
        session.set_output({"result": result})
        session.set_reasoning("Why this decision was made")
        
        # Track individual item evaluations
        for item in items:
            session.add_evaluation(
                id=item["id"],
                label=item["name"],
                metrics={"score": item["score"]},
                filter_results={
                    "threshold": {"passed": item["score"] > 0.5, "detail": f"{item['score']} vs 0.5"}
                },
                qualified=item["score"] > 0.5
            )
```

## Project Structure

```
x-ray/
├── xray/                   # Python library
│   ├── models.py           # Pydantic data models
│   ├── session.py          # XRaySession context manager
│   ├── storage.py          # JSON file storage
│   └── server.py           # FastAPI endpoints
├── demo/                   # Demo application
│   ├── mock_data.py        # Sample product data
│   └── competitor_selection.py  # 4-step pipeline demo
├── dashboard/              # Next.js dashboard
│   └── src/app/            # React components
└── traces/                 # Generated trace files (gitignored)
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/traces` | GET | List all traces |
| `/api/traces/{id}` | GET | Get trace details |
| `/api/traces/{id}` | DELETE | Delete a trace |

## Known Limitations

- File-based storage (not production-ready for scale)
- No authentication
- Traces must complete before viewing (no real-time streaming)
- Synchronous pipelines only

## Future Improvements

- SQLite/Postgres storage backend
- Trace comparison and diff view
- Real-time streaming for long-running pipelines
- Async pipeline support
- Export/import traces
