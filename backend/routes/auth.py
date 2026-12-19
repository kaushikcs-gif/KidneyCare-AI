from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from typing import Any

from services.auth import create_access_token, hash_password, require_role, verify_password
from services.database import database

router = APIRouter()


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=2, max_length=100)
    role: str = Field(pattern="^(patient|doctor)$")

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest) -> dict[str, str]:
    if await database.users.find_one({"email": payload.email.lower()}):
        raise HTTPException(status_code=409, detail="An account with this email already exists")

    user_id = str(uuid4())
    await database.users.insert_one({
        "_id": user_id,
        "email": payload.email.lower(),
        "full_name": payload.full_name.strip(),
        "role": payload.role,
        "approval_status": "pending" if payload.role == "doctor" else "approved",
        "password_hash": hash_password(payload.password),
        "created_at": datetime.now(timezone.utc),
    })
    return {"access_token": create_access_token(user_id, payload.role), "token_type": "bearer"}


@router.post("/login")
async def login(payload: LoginRequest) -> dict[str, str]:
    user = await database.users.find_one({"email": payload.email.lower()})
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if user["role"] == "doctor" and user.get("approval_status") != "approved":
        raise HTTPException(status_code=403, detail="Doctor account is awaiting administrator approval")
    return {"access_token": create_access_token(user["_id"], user["role"]), "token_type": "bearer"}


@router.get("/doctors/pending", dependencies=[Depends(require_role("admin"))])
async def list_pending_doctors() -> list[dict[str, Any]]:
    pending = await database.users.find(
        {"role": "doctor", "approval_status": "pending"},
        {"password_hash": 0},
    ).sort("created_at", 1).to_list(length=100)
    for doctor in pending:
        doctor["_id"] = str(doctor["_id"])
    return pending


class DoctorApprovalRequest(BaseModel):
    doctor_id: str
    decision: str = Field(pattern="^(approve|reject)$")


@router.post("/doctors/approval", dependencies=[Depends(require_role("admin"))])
async def decide_doctor_approval(payload: DoctorApprovalRequest) -> dict[str, str]:
    new_status = "approved" if payload.decision == "approve" else "rejected"
    result = await database.users.update_one(
        {"_id": payload.doctor_id, "role": "doctor"},
        {"$set": {"approval_status": new_status, "reviewed_at": datetime.now(timezone.utc)}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Doctor account not found")
    return {"doctor_id": payload.doctor_id, "approval_status": new_status}
