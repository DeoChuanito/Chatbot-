import base64
import os
import tempfile
from fastapi import APIRouter
from pydantic import BaseModel
import edge_tts
from gtts import gTTS

router = APIRouter(prefix='/tts', tags=['tts'])


class TTSRequest(BaseModel):
    text: str


@router.post('')
async def tts(req: TTSRequest):
    text = (req.text or '').strip()
    if not text:
        return {'audioBase64': None}

    fd, path = tempfile.mkstemp(suffix='.mp3')
    os.close(fd)
    try:
        # Try edge-tts first
        try:
            communicate = edge_tts.Communicate(text, voice='id-ID-ArdiNeural')
            await communicate.save(path)
        except Exception:
            # Fallback gTTS
            gTTS(text=text, lang='id').save(path)

        with open(path, 'rb') as f:
            b64 = base64.b64encode(f.read()).decode('utf-8')
        return {'audioBase64': b64}
    finally:
        if os.path.exists(path):
            os.remove(path)
