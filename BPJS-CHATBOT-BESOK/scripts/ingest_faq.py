import hashlib
import pandas as pd
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import ollama
import os
from dotenv import load_dotenv

load_dotenv()

QDRANT_URL = os.getenv('QDRANT_URL', 'local')
QDRANT_PATH = os.getenv('QDRANT_PATH', './.qdrant')
COLLECTION = os.getenv('QDRANT_COLLECTION', 'bpjs_faq')
OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
OLLAMA_EMBED_MODEL = os.getenv('OLLAMA_EMBED_MODEL', 'nomic-embed-text')

client_ollama = ollama.Client(host=OLLAMA_BASE_URL)


def embed(text: str):
    safe_text = text[:1800]
    res = client_ollama.embeddings(model=OLLAMA_EMBED_MODEL, prompt=safe_text)
    return res['embedding']


def make_id(text: str) -> int:
    return int(hashlib.md5(text.encode('utf-8')).hexdigest()[:12], 16)


def main():
    df = pd.read_csv('data/bpjs_faq.csv')
    if QDRANT_URL == 'local':
        client = QdrantClient(path=QDRANT_PATH)
    else:
        client = QdrantClient(url=QDRANT_URL)

    sample_vec = embed('tes')
    dim = len(sample_vec)

    if not client.collection_exists(COLLECTION):
        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
        )

    points = []
    for _, row in df.iterrows():
        pertanyaan = str(row.get('pertanyaan', ''))
        jawaban = str(row.get('jawaban', ''))
        referensi = str(row.get('referensi', ''))
        category = str(row.get('category', ''))
        sub_category = str(row.get('sub_category', ''))

        text = f"{pertanyaan}\n{jawaban}\n{referensi}"
        vec = embed(text)
        pid = make_id(text)

        points.append(
            PointStruct(
                id=pid,
                vector=vec,
                payload={
                    'pertanyaan': pertanyaan,
                    'jawaban': jawaban,
                    'referensi': referensi,
                    'category': category,
                    'sub_category': sub_category,
                },
            )
        )

    client.upsert(collection_name=COLLECTION, points=points)
    print(f'Ingest selesai. Total data: {len(points)}')


if __name__ == '__main__':
    main()
