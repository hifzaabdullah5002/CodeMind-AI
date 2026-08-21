"""ChromaDB wrapper -- one collection per uploaded repo, so queries never
leak results across different repos."""

import chromadb

from app.core.config import CHROMA_DIR
from app.services.embeddings import embed_query, embed_texts

_client = None


def get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return _client


def collection_name(repo_id: str) -> str:
    return f"repo_{repo_id}"


def index_chunks(repo_id: str, chunks: list[dict]) -> int:
    """Embeds and stores chunks for a repo. Returns the number indexed."""
    if not chunks:
        return 0

    client = get_client()
    # explicit cosine space -- Chroma's default is squared L2, which made
    # "similarity = 1 - distance" produce nonsense (even negative) values
    collection = client.get_or_create_collection(
        collection_name(repo_id), metadata={"hnsw:space": "cosine"}
    )

    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)
    ids = [f"{repo_id}_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "file_path": c["file_path"],
            "file_name": c["file_name"],
            "start_line": c["start_line"],
            "end_line": c["end_line"],
            "chunk_type": c["chunk_type"],
        }
        for c in chunks
    ]

    collection.add(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
    return len(chunks)


def query_repo(repo_id: str, question: str, top_k: int = 5) -> list[dict]:
    client = get_client()
    try:
        collection = client.get_collection(collection_name(repo_id))
    except Exception:
        return []

    query_embedding = embed_query(question)
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)

    matches = []
    for doc, meta, distance in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
        matches.append({
            "snippet": doc,
            "file_path": meta["file_path"],
            "file_name": meta["file_name"],
            "start_line": meta["start_line"],
            "end_line": meta["end_line"],
            "similarity": round(1 - distance, 3),
        })
    return matches
