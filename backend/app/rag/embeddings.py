from sentence_transformers import SentenceTransformer
import numpy as np

_model = None

def get_embedding_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model

def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Converts list of texts to list of embeddings"""
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return np.array(embeddings).tolist()

def get_single_embedding(text: str) -> list[float]:
    """Converts single text to embedding"""
    model = get_embedding_model()
    embedding = model.encode([text], show_progress_bar=False)
    return np.array(embedding)[0].tolist()