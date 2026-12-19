from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AssessmentInput(BaseModel):
    age: float | None = Field(default=None, ge=0, le=130)
    bp: float | None = Field(default=None, ge=0, le=300)
    sg: float | None = Field(default=None, ge=1.0, le=1.04)
    al: int | None = Field(default=None, ge=0, le=5)
    su: int | None = Field(default=None, ge=0, le=5)
    rbc: Literal["normal", "abnormal"] | None = None
    pc: Literal["normal", "abnormal"] | None = None
    pcc: Literal["present", "notpresent"] | None = None
    ba: Literal["present", "notpresent"] | None = None
    bgr: float | None = Field(default=None, ge=0)
    bu: float | None = Field(default=None, ge=0)
    sc: float | None = Field(default=None, ge=0)
    sod: float | None = Field(default=None, ge=0)
    pot: float | None = Field(default=None, ge=0)
    hemo: float | None = Field(default=None, ge=0)
    pcv: float | None = Field(default=None, ge=0)
    wc: float | None = Field(default=None, ge=0)
    rc: float | None = Field(default=None, ge=0)
    htn: Literal["yes", "no"] | None = None
    dm: Literal["yes", "no"] | None = None
    cad: Literal["yes", "no"] | None = None
    appet: Literal["good", "poor"] | None = None
    pe: Literal["yes", "no"] | None = None
    ane: Literal["yes", "no"] | None = None


class AssessmentRecord(AssessmentInput):
    patient_id: str
    created_at: datetime
    model_status: Literal["not_integrated", "available"] = "not_integrated"
    prediction: dict | None = None
