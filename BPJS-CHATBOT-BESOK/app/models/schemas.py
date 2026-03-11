from pydantic import BaseModel, Field
from typing import Optional, List


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=3)
    user_id: Optional[str] = None


class SourceItem(BaseModel):
    pertanyaan: str
    jawaban: str
    referensi: Optional[str] = None
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceItem]


class AppointmentRequest(BaseModel):
    patient_name: str
    doctor_name: str
    facility_name: str
    date: str
    time: str
    notes: Optional[str] = None


class AppointmentUpdateRequest(BaseModel):
    doctor_name: Optional[str] = None
    facility_name: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None


class AppointmentResponse(BaseModel):
    id: int
    status: str
    message: str


class AppointmentItem(BaseModel):
    id: int
    patient_name: str
    doctor_name: str
    facility_name: str
    date: str
    time: str
    notes: Optional[str] = None
    status: str
