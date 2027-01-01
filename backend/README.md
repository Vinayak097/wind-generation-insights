# Electric City Backend

FastAPI service for the Electric City project.

## Setup

From the `backend` directory, create and activate a virtual environment, then install
the project and development dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Run

```powershell
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`; interactive API documentation is at
`http://127.0.0.1:8000/docs`. The health endpoint is `GET /health`.

## Test

```powershell
pytest
```
