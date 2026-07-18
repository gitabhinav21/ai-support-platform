import os
from app.rag.embeddings import get_embeddings
from app.rag.vector_store import create_collection, add_documents

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """
    Splits text into overlapping chunks
    
    chunk_size: max characters per chunk
    overlap: characters shared between consecutive chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        
        # Try to end at a sentence boundary
        if end < len(text):
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            boundary = max(last_period, last_newline)
            if boundary > chunk_size // 2:
                chunk = text[start:start + boundary + 1]
                end = start + boundary + 1
        
        chunks.append(chunk.strip())
        start = end - overlap
    
    return [c for c in chunks if len(c) > 50]  # filter out tiny chunks


def ingest_markdown_file(filepath: str, source_name: str) -> int:
    """
    Ingests a markdown file into Qdrant
    Returns number of chunks ingested
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split into chunks
    chunks = chunk_text(content)
    
    # Create metadata for each chunk
    metadatas = [
        {"source": source_name, "file": filepath}
        for _ in chunks
    ]
    
    # Get embeddings
    print(f"Getting embeddings for {len(chunks)} chunks from {source_name}...")
    embeddings = get_embeddings(chunks)
    
    # Store in Qdrant
    add_documents(chunks, metadatas, embeddings)
    
    return len(chunks)


def ingest_all_documents():
    """
    Ingests all documents from knowledge_base folder into Qdrant
    Run this once to populate the vector database
    """
    print("Starting document ingestion...")
    
    # Create collection first
    create_collection()
    
    # Path to knowledge base
    kb_path = os.path.join(
        os.path.dirname(__file__),
        '..', '..', '..', 'knowledge_base'
    )
    kb_path = os.path.abspath(kb_path)
    
    total_chunks = 0
    
    # Ingest each markdown file
    files = {
        'faq.md': 'FAQ',
        'policies.md': 'Policies',
        'products.md': 'Products'
    }
    
    for filename, source_name in files.items():
        filepath = os.path.join(kb_path, filename)
        if os.path.exists(filepath):
            chunks = ingest_markdown_file(filepath, source_name)
            total_chunks += chunks
            print(f"✅ Ingested {chunks} chunks from {filename}")
        else:
            print(f"⚠️ File not found: {filepath}")
    
    print(f"\n✅ Total ingestion complete: {total_chunks} chunks stored in Qdrant")
    return total_chunks


if __name__ == "__main__":
    ingest_all_documents()