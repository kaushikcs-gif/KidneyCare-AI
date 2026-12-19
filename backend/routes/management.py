from datetime import date, datetime, timezone
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from motor.motor_asyncio import AsyncIOMotorGridFSBucket
from pydantic import BaseModel, Field
from starlette.responses import StreamingResponse

from services.auth import current_user, require_role
from services.database import database

router = APIRouter()
MAX_DOCUMENT_BYTES = 10 * 1024 * 1024
ALLOWED_DOCUMENT_TYPES = {"application/pdf", "image/jpeg", "image/png"}


@router.post("/documents", status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...), user: dict[str, Any] = Depends(require_role("patient"))) -> dict[str, Any]:
    if file.content_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported document type")
    contents = await file.read(MAX_DOCUMENT_BYTES + 1)
    if len(contents) > MAX_DOCUMENT_BYTES:
        raise HTTPException(status_code=413, detail="Document exceeds the 10 MB limit")

    bucket = AsyncIOMotorGridFSBucket(database, bucket_name="medical_documents")
    file_id = await bucket.upload_from_stream(
        file.filename or "medical-document",
        contents,
        metadata={"owner_id": user["_id"], "content_type": file.content_type},
    )
    document = {
        "_id": str(uuid4()),
        "owner_id": user["_id"],
        "authorized_doctor_ids": [],
        "file_id": file_id,
        "filename": file.filename or "medical-document",
        "content_type": file.content_type,
        "size": len(contents),
        "created_at": datetime.now(timezone.utc),
    }
    await database.medical_documents.insert_one(document)
    return {"id": document["_id"], "filename": document["filename"], "status": "uploaded"}


@router.get("/documents")
async def list_documents(user: dict[str, Any] = Depends(current_user)) -> list[dict[str, Any]]:
    if user["role"] == "patient":
        query = {"owner_id": user["_id"]}
    elif user["role"] == "doctor":
        query = {"authorized_doctor_ids": user["_id"]}
    else:
        query = {}
    return await database.medical_documents.find(query, {"file_id": 0, "_id": 0}).sort("created_at", -1).to_list(length=100)


@router.get("/documents/{document_id}")
async def download_document(document_id: str, user: dict[str, Any] = Depends(current_user)) -> StreamingResponse:
    document = await database.medical_documents.find_one({"_id": document_id})
    if not document or (user["role"] == "patient" and document["owner_id"] != user["_id"]) or (user["role"] == "doctor" and user["_id"] not in document.get("authorized_doctor_ids", [])):
        raise HTTPException(status_code=404, detail="Document not found")

    bucket = AsyncIOMotorGridFSBucket(database, bucket_name="medical_documents")
    contents = await bucket.open_download_stream(document["file_id"])
    return StreamingResponse(contents, media_type=document["content_type"], headers={"Content-Disposition": f'attachment; filename="{document["filename"]}"'})


class AppointmentRequest(BaseModel):
    doctor_id: str
    scheduled_for: datetime
    reason: str = Field(min_length=1, max_length=500)


@router.post("/appointments", status_code=status.HTTP_201_CREATED)
async def request_appointment(payload: AppointmentRequest, user: dict[str, Any] = Depends(require_role("patient"))) -> dict[str, str]:
    appointment_id = str(uuid4())
    await database.appointments.insert_one({"_id": appointment_id, "patient_id": user["_id"], **payload.model_dump(), "status": "requested", "created_at": datetime.now(timezone.utc)})
    return {"id": appointment_id, "status": "requested"}


@router.get("/appointments")
async def list_appointments(user: dict[str, Any] = Depends(current_user)) -> list[dict[str, Any]]:
    query = {"patient_id": user["_id"]} if user["role"] == "patient" else {"doctor_id": user["_id"]}
    return await database.appointments.find(query, {"_id": 0}).sort("scheduled_for", 1).to_list(length=100)


@router.get("/notifications")
async def list_notifications(user: dict[str, Any] = Depends(current_user)) -> list[dict[str, Any]]:
    return await database.notifications.find({"user_id": user["_id"]}, {"_id": 0}).sort("created_at", -1).to_list(length=100)


@router.get("/admin/overview")
async def admin_overview(user: dict[str, Any] = Depends(require_role("admin"))) -> dict[str, Any]:
    return {
        "users": await database.users.count_documents({}),
        "patients": await database.users.count_documents({"role": "patient"}),
        "doctors": await database.users.count_documents({"role": "doctor"}),
        "pending_doctors": await database.users.count_documents({"role": "doctor", "approval_status": "pending"}),
        "predictions": await database.assessments.count_documents({"prediction": {"$ne": None}}),
    }
