from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, status

from machine_learning.predict import predict
from models.assessment import AssessmentInput
from services.auth import require_role
from services.database import database

router = APIRouter()


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_assessment(payload: AssessmentInput, user: dict[str, Any] = Depends(require_role("patient"))) -> dict[str, Any]:
    values = payload.model_dump()
    model_result = predict(values)
    record = {
        "_id": str(uuid4()),
        "patient_id": user["_id"],
        "created_at": datetime.now(timezone.utc),
        **values,
        **model_result,
    }
    await database.assessments.insert_one(record)
    return {"id": record["_id"], "model_status": record["model_status"], "prediction": record["prediction"], "message": record["message"]}


@router.get("")
async def list_assessments(user: dict[str, Any] = Depends(require_role("patient", "doctor"))) -> list[dict[str, Any]]:
    query = {} if user["role"] == "doctor" else {"patient_id": user["_id"]}
    records = await database.assessments.find(query, {"_id": 0}).sort("created_at", -1).to_list(length=100)
    return records
