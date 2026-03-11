import ollama
from app.core.config import settings


class QwenClient:
    def __init__(self):
        self.client = ollama.Client(host=settings.ollama_base_url)

    async def embed(self, text: str) -> list[float]:
        res = self.client.embeddings(model=settings.ollama_embed_model, prompt=text)
        return res["embedding"]

    async def chat(self, system_prompt: str, user_prompt: str) -> str:
        res = self.client.chat(
            model=settings.ollama_chat_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            options={"temperature": 0.2},
        )
        return res["message"]["content"]
