# BPJS Chatbot (RAG + Qwen Local via Ollama)

Chatbot BPJS Kesehatan berbasis RAG dengan fitur appointment dokter, mode gratis (local).

## Fitur v1+
- Tanya jawab FAQ BPJS (grounded-friendly: fakta dari dataset, bahasa tetap ramah)
- Intent routing untuk pertanyaan umum penting (definisi BPJS, kanal layanan, appointment trigger)
- Appointment API lengkap (create/list/update/cancel + slot mock)
- Web UI modern + avatar Xavier
- STT (speech-to-text) via Web Speech API
- TTS backend (edge-tts + fallback gTTS)
- Quick Appointment panel (form klik)
- Monitoring metrics + Grafana dashboard

## Struktur
- `app/api` endpoint FastAPI
- `app/services` logic intent + RAG
- `app/core/metrics.py` metrics Prometheus
- `app/web` frontend web chat
- `monitoring/` config Prometheus + Grafana dashboard
- `scripts/ingest_faq.py` ingest FAQ ke Qdrant
- `data/bpjs_faq.csv` dataset

## Jalankan
1. Pastikan Ollama terinstall
2. Pull model lokal:
   - `ollama pull qwen2.5:1.5b-instruct`
   - `ollama pull nomic-embed-text`
3. Install dependency:
   - `python -m pip install -r requirements.txt`
4. Ingest data FAQ:
   - `python scripts/ingest_faq.py`
5. Start app:
   - `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`
6. Buka web:
   - `http://127.0.0.1:8000`

## Endpoint utama
- `GET /health`
- `GET /metrics`
- `POST /chat`
- `POST /tts`
- `POST /appointments`
- `GET /appointments`
- `PATCH /appointments/{id}`
- `DELETE /appointments/{id}`
- `GET /appointments/slots?date=YYYY-MM-DD`

## Monitoring Grafana (opsional)
1. Pastikan API sudah running di `http://127.0.0.1:8000`
2. Jalankan stack monitoring:
   - `docker compose up -d prometheus grafana`
3. Buka Grafana:
   - `http://127.0.0.1:3000`
   - login default: `admin / admin`
4. Dashboard otomatis: **BPJS Chatbot Overview**
