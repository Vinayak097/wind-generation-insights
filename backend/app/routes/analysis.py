import json
from pathlib import Path
from fastapi import APIRouter, HTTPException

router = APIRouter(
    prefix="/api/analysis",
    tags=["Analysis"]
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@router.get("/summary")
def get_summary():
    file_path = DATA_DIR / "summary.json"

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        data["missingPeriods"] = (
            data["expectedPeriods"] - data["matchedPeriods"]
        )

        return data

    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="Historical analysis data is not available"
        )

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Invalid summary data"
        )