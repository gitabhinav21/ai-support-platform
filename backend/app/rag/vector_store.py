from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from qdrant_client.http.models import PointStruct
from app.core.config import settings
import uuid

COLLECTION_NAME = "knowledge_base"
VECTOR_SIZE = 384


def get_qdrant_client():
    return QdrantClient(
        host=settings.qdrant_host,
        port=settings.qdrant_port
    )


def create_collection():
    client = get_qdrant_client()
    collections = client.get_collections().collections
    names = [c.name for c in collections]
    if COLLECTION_NAME not in names:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )
        print("Created Qdrant collection")
    else:
        print("Qdrant collection already exists")


def add_documents(texts, metadatas, embeddings):
    client = get_qdrant_client()
    points = []
    for text, metadata, embedding in zip(texts, metadatas, embeddings):
        points.append(PointStruct(
            id=str(uuid.uuid4()),
            vector=embedding,
            payload={"text": text, **metadata}
        ))
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"Added {len(points)} documents to Qdrant")


def search_similar(query_embedding, limit=3):
    client = get_qdrant_client()
    results = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_embedding,
        limit=limit
    )
    return [
        {
            "text": (r.payload or {}).get("text", ""),
            "source": (r.payload or {}).get("source", ""),
            "score": r.score
        }
        for r in results
    ]