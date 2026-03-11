from fastapi import FastAPI
from fastapi.responses import FileResponse, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.api.chat import router as chat_router
from app.api.appointments import router as appointment_router
from app.api.tts import router as tts_router
from app.api.dashboard import router as dashboard_router
from app.db.base import Base
from app.db.session import engine
from app.models.appointment import Appointment  # noqa: F401

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)
app.include_router(chat_router)
app.include_router(appointment_router)
app.include_router(tts_router)
app.include_router(dashboard_router)
app.mount('/web', StaticFiles(directory='app/web'), name='web')


@app.get('/health')
def health():
    return {'status': 'ok', 'app': settings.app_name}


@app.get('/')
def home():
    return FileResponse('app/web/index.html')


@app.get('/metrics')
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get('/dashboard')
def dashboard_page():
    return FileResponse('app/web/dashboard.html')
