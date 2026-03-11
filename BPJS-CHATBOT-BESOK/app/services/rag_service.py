from qdrant_client import QdrantClient
from qdrant_client.models import Filter
from app.core.config import settings
from app.services.qwen_client import QwenClient


SYSTEM_PROMPT = """Kamu adalah asisten BPJS Kesehatan.
Peranmu HANYA merapikan bahasa agar lebih santai dan jelas.
Aturan wajib:
1) Jangan menambah fakta baru.
2) Jangan mengubah makna fakta dari sumber.
3) Jika ada informasi yang tidak ada di sumber, jangan ditulis.
4) Bahasa Indonesia yang ramah, singkat, mudah dipahami."""

SMALL_TALK = {
    'halo', 'hai', 'hi', 'pagi', 'siang', 'sore', 'malam', 'assalamualaikum', 'permisi', 'hello'
}

SERVICE_LOCATION_HINTS = (
    'di mana', 'dimana', 'layanan bpjs', 'pakai bpjs', 'menggunakan bpjs', 'kanal layanan', 'tempat layanan'
)

SERVICE_LOCATION_TEMPLATE = (
    'Layanan BPJS Kesehatan bisa diakses lewat beberapa kanal:\n'
    '1) FKTP terdaftar (puskesmas/klinik/dokter keluarga) untuk layanan awal.\n'
    '2) FKRTL (rumah sakit rujukan) jika ada rujukan/indikasi medis.\n'
    '3) Kantor BPJS Kesehatan untuk administrasi kepesertaan.\n'
    '4) BPJS Keliling untuk layanan administratif tertentu.\n'
    '5) Layanan digital Mobile JKN/PANDAWA/Care Center 165 untuk info dan bantuan.\n\n'
    'Kalau mau, aku bisa bantu pilih kanal paling tepat sesuai kebutuhanmu sekarang.'
)

STOPWORDS = {
    'di', 'ke', 'dan', 'yang', 'untuk', 'dari', 'atau', 'dengan', 'apa', 'bagaimana', 'kapan', 'dimana', 'mana',
    'saya', 'aku', 'kami', 'kamu', 'itu', 'ini', 'pada', 'dalam', 'jadi', 'ada', 'saja', 'bisa'
}


class RAGService:
    def __init__(self):
        if settings.qdrant_url == 'local':
            self.qdrant = QdrantClient(path=settings.qdrant_path)
        else:
            self.qdrant = QdrantClient(url=settings.qdrant_url)
        self.qwen = QwenClient()

    @staticmethod
    def _clean_ref(value: str) -> str:
        if not value or str(value).strip().lower() == 'nan':
            return '-'
        return str(value).strip()

    @staticmethod
    def _tokens(text: str) -> set[str]:
        raw = ''.join(ch.lower() if ch.isalnum() or ch.isspace() else ' ' for ch in text)
        toks = [t for t in raw.split() if len(t) > 2 and t not in STOPWORDS]
        return set(toks)

    def _rerank(self, question: str, sources: list[dict]) -> list[dict]:
        q_toks = self._tokens(question)
        if not q_toks:
            return sources

        for s in sources:
            doc_toks = self._tokens(f"{s['pertanyaan']} {s['jawaban'][:400]}")
            overlap = len(q_toks & doc_toks) / max(1, len(q_toks))
            s['hybrid_score'] = float(s['score']) * 0.7 + overlap * 0.3

        return sorted(sources, key=lambda x: x.get('hybrid_score', x['score']), reverse=True)

    @staticmethod
    def _is_grounded(rewritten: str, source: str) -> bool:
        """Simple semantic guard: rewritten must share enough key tokens with source."""
        src_toks = RAGService._tokens(source)
        rw_toks = RAGService._tokens(rewritten)
        if not src_toks or not rw_toks:
            return False
        overlap = len(src_toks & rw_toks) / max(1, len(rw_toks))
        return overlap >= 0.45

    async def answer(self, question: str):
        q_clean = question.strip().lower()
        if q_clean in SMALL_TALK:
            return (
                'Halo bro! 👋 Aku Xavier. Aku bisa bantu info BPJS, kepesertaan, rujukan, dan bikin appointment dokter. Mau tanya apa dulu?',
                [],
            )

        if any(h in q_clean for h in SERVICE_LOCATION_HINTS):
            return (SERVICE_LOCATION_TEMPLATE, [])

        vec = await self.qwen.embed(question)
        hits = self.qdrant.search(
            collection_name=settings.qdrant_collection,
            query_vector=vec,
            limit=settings.top_k,
            query_filter=Filter(must=[]),
        )

        sources = []
        for h in hits:
            p = h.payload or {}
            sources.append(
                {
                    'pertanyaan': p.get('pertanyaan', ''),
                    'jawaban': p.get('jawaban', ''),
                    'referensi': self._clean_ref(p.get('referensi', '')),
                    'score': float(h.score),
                }
            )

        if not sources:
            return (
                'Maaf, aku belum nemu info yang relevan di FAQ BPJS. Coba cek kanal resmi BPJS (Care Center 165/PANDAWA) ya bro.',
                [],
            )

        sources = self._rerank(question, sources)
        best = sources[0]

        if best['score'] < settings.min_score and best.get('hybrid_score', 0) < 0.62:
            return (
                'Aku belum cukup yakin dari data FAQ yang ada untuk jawab ini dengan aman. Coba verifikasi ke kanal resmi BPJS (Care Center 165/PANDAWA) ya.',
                sources,
            )

        source_answer = (best['jawaban'] or '').strip()
        if not source_answer:
            return ('Maaf, jawaban belum tersedia di dataset FAQ saat ini.', sources)

        # Grounded-friendly rewrite: AI hanya merapikan bahasa.
        prompt = (
            f"Pertanyaan pengguna: {question}\n\n"
            f"Sumber fakta (JANGAN diubah maknanya):\n{source_answer}\n\n"
            "Tolong rapikan jadi bahasa santai, tetap akurat, maksimal 4 kalimat."
        )

        try:
            rewritten = (await self.qwen.chat(SYSTEM_PROMPT, prompt)).strip()
            if rewritten and self._is_grounded(rewritten, source_answer):
                return rewritten, sources
            return source_answer, sources
        except Exception:
            return source_answer, sources
