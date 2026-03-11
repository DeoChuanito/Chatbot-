import re
from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse, SourceItem
from app.services.rag_service import RAGService
from app.services.intent_router import detect_intent
from app.db.session import SessionLocal
from app.models.appointment import Appointment
from app.core.metrics import chat_requests_total

router = APIRouter(prefix='/chat', tags=['chat'])
rag = RAGService()


BOOKING_KEYWORDS = ('booking', 'appointment', 'janji', 'buat janji', 'daftar dokter')
APPOINTMENT_TRIGGER = ('mau bikin appointment', 'saya mau bikin appointment', 'aku mau bikin appointment')


def _extract_booking_fields(text: str):
    t = text.strip()
    date_match = re.search(r'(\d{4}-\d{2}-\d{2})', t)
    time_match = re.search(r'\b([01]\d|2[0-3]):([0-5]\d)\b', t)
    doctor_match = re.search(r'dengan\s+(dr\.?\s*[A-Za-z]+(?:\s+[A-Za-z]+)*)\s+di\s+', t, re.IGNORECASE)
    patient_match = re.search(r'untuk\s+(.+?)\s+dengan\s+', t, re.IGNORECASE)
    facility_match = re.search(r'\sdi\s+(.+?)\s+tanggal\s+\d{4}-\d{2}-\d{2}', t, re.IGNORECASE)

    return {
        'patient_name': patient_match.group(1).strip() if patient_match else None,
        'doctor_name': doctor_match.group(1).strip() if doctor_match else None,
        'facility_name': facility_match.group(1).strip() if facility_match else None,
        'date': date_match.group(1) if date_match else None,
        'time': time_match.group(0) if time_match else None,
    }


def _is_booking_intent(text: str) -> bool:
    low = text.lower()
    return any(k in low for k in BOOKING_KEYWORDS)


def _is_trigger(text: str) -> bool:
    low = text.lower().strip()
    return any(t in low for t in APPOINTMENT_TRIGGER)


def _is_booking_command(text: str) -> bool:
    return text.lower().strip().startswith('booking appointment untuk')


@router.post('', response_model=ChatResponse)
async def chat(req: ChatRequest):
    try:
        chat_requests_total.inc()
        intent = detect_intent(req.question)
        if intent.intent in {'small_talk', 'bpjs_definition', 'service_location', 'service_types', 'appointment_trigger'}:
            if intent.intent == 'small_talk':
                return ChatResponse(
                    answer='Halo bro! 👋 Aku Xavier. Aku bisa bantu info BPJS, kepesertaan, rujukan, dan bikin appointment dokter. Mau tanya apa dulu?',
                    sources=[],
                )
            return ChatResponse(answer=intent.answer or '', sources=[])

        if _is_booking_intent(req.question) and not _is_booking_command(req.question):
            return ChatResponse(
                answer='Bilang dulu: "mau bikin appointment". Nanti aku kasih format bookingnya ya bro 🙂',
                sources=[],
            )

        if _is_booking_command(req.question):
            fields = _extract_booking_fields(req.question)
            missing = [k for k, v in fields.items() if not v]
            if missing:
                return ChatResponse(
                    answer=(
                        'Data booking belum lengkap. Format wajib:\n'
                        '"Booking appointment untuk <nama> dengan <dr. nama> di <faskes> tanggal YYYY-MM-DD jam HH:MM"'
                    ),
                    sources=[],
                )

            db = SessionLocal()
            try:
                appt = Appointment(
                    patient_name=fields['patient_name'],
                    doctor_name=fields['doctor_name'],
                    facility_name=fields['facility_name'],
                    date=fields['date'],
                    time=fields['time'],
                    notes='Dibuat via chat',
                    status='booked',
                )
                db.add(appt)
                db.commit()
                db.refresh(appt)
            finally:
                db.close()

            return ChatResponse(
                answer=(
                    f"Booking berhasil ✅\n"
                    f"ID: {appt.id}\n"
                    f"Pasien: {appt.patient_name}\n"
                    f"Dokter: {appt.doctor_name}\n"
                    f"Faskes: {appt.facility_name}\n"
                    f"Tanggal: {appt.date} {appt.time}"
                ),
                sources=[],
            )

        answer, sources = await rag.answer(req.question)
        return ChatResponse(
            answer=answer,
            sources=[SourceItem(**s) for s in sources],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
