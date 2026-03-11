from fastapi import APIRouter
from sqlalchemy import text
from app.db.session import SessionLocal
from prometheus_client import REGISTRY

router = APIRouter(prefix='/api', tags=['dashboard'])


def _counter(name: str) -> float:
    for metric in REGISTRY.collect():
        if metric.name == name:
            for s in metric.samples:
                if s.name == name + '_total' or s.name == name:
                    return float(s.value)
    return 0.0


@router.get('/dashboard-summary')
def dashboard_summary():
    db = SessionLocal()
    try:
        created = db.execute(text("select count(*) from appointments")).scalar() or 0
        cancelled = db.execute(text("select count(*) from appointments where status='cancelled'" )).scalar() or 0
    finally:
        db.close()

    chat_total = int(_counter('bpjs_chat_requests'))
    appt_created = int(_counter('bpjs_appointments_created')) or int(created)
    appt_cancelled = int(_counter('bpjs_appointments_cancelled')) or int(cancelled)
    denom = max(1, appt_created)
    ratio = round((appt_cancelled / denom) * 100, 2)

    return {
        'chat_total': chat_total,
        'appointment_created': appt_created,
        'appointment_cancelled': appt_cancelled,
        'cancel_ratio': ratio,
    }
