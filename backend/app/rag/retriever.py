from app.rag.embeddings import get_single_embedding
from app.rag.vector_store import search_similar


def retrieve_relevant_docs(query: str, limit: int = 3) -> str:
    """
    Main retrieval function used by agents
    
    Takes a query → finds relevant docs → returns as formatted string
    """
    # Convert query to embedding
    query_embedding = get_single_embedding(query)
    
    # Search Qdrant
    results = search_similar(query_embedding, limit=limit)
    
    if not results:
        return ""
    
    # Format results as context string
    context_parts = []
    for i, result in enumerate(results, 1):
        if result['score'] > 0.3:  # only include relevant results
            context_parts.append(
                f"[Source: {result['source']}]\n{result['text']}"
            )
    
    return "\n\n---\n\n".join(context_parts)


def retrieve_for_faq(question: str) -> str:
    """Retrieves relevant FAQ and policy documents for a question"""
    return retrieve_relevant_docs(question, limit=3)


def retrieve_for_refund(query: str) -> str:
    """Retrieves relevant refund policy documents"""
    return retrieve_relevant_docs(query, limit=2)