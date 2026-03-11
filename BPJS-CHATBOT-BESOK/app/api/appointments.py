from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.appointment import Appointment
from app.models.schemas import (
    AppointmentRequest,
    AppointmentResponse,
    AppointmentUpdateRequest,
    AppointmentItem,
)
from app.core.metrics import (
    appointment_created_total,
    appointment_cancelled_total,
    appointment_rescheduled_total,
)

router = APIRouter(prefix='/appointments', tags=['appointments'])


@router.post('', response_model=AppointmentResponse)
def create_appointment(req: AppointmentRequest, db: Session = Depends(get_db)):
    appt = Appointment(
        patient_name=req.patient_name,
        doctor_name=req.doctor_name,
        facility_name=req.facility_name,
        date=req.date,
        time=req.time,
        notes=req.notes,
        status='booked',
    )
    db.add(appt)
    db.commit()
    db.refresh(appt)
    appointment_created_total.inc()

    return AppointmentResponse(
        id=appt.id,
        status=appt.status,
        message='Appointment berhasil dibuat',
    )


@router.get('', response_model=list[AppointmentItem])
def list_appointments(db: Session = Depends(get_db)):
    rows = db.query(Appointment).order_by(Appointment.id.desc()).all()
    return [
        AppointmentItem(
            id=r.id,
            patient_name=r.patient_name,
            doctor_name=r.doctor_name,
            facility_name=r.facility_name,
            date=r.date,
            time=r.time,
            notes=r.notes,
            status=r.status,
        )
        for r in rows
    ]


@router.patch('/{appointment_id}', response_model=AppointmentResponse)
def update_appointment(appointment_id: int, req: AppointmentUpdateRequest, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail='Appointment tidak ditemukan')

    payload = req.model_dump(exclude_none=True)
    for k, v in payload.items():
        setattr(appt, k, v)

    db.commit()
    db.refresh(appt)
    appointment_rescheduled_total.inc()
    return AppointmentResponse(id=appt.id, status=appt.status, message='Appointment berhasil diupdate')


@router.delete('/{appointment_id}', response_model=AppointmentResponse)
def cancel_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail='Appointment tidak ditemukan')

    appt.status = 'cancelled'
    db.commit()
    db.refresh(appt)
    appointment_cancelled_total.inc()
    return AppointmentResponse(id=appt.id, status=appt.status, message='Appointment dibatalkan')


@router.get('/slots')
def get_slots(date: str):
    # mock slot awal v1, nanti tinggal integrasi API RS/Faskes
    return {
        'date': date,
        'slots': [
            {'doctor_name': 'dr. Andi', 'facility_name': 'FKTP Sehat', 'time': '09:00'},
            {'doctor_name': 'dr. Andi', 'facility_name': 'FKTP Sehat', 'time': '10:30'},
            {'doctor_name': 'dr. Bunga', 'facility_name': 'Klinik Nusantara', 'time': '13:00'},
            {'doctor_name': 'dr. Bunga', 'facility_name': 'Klinik Nusantara', 'time': '15:30'},
        ],
    }
