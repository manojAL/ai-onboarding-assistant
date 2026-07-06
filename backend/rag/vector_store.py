import chromadb
import config
from rag.loader import load_documents
from rag.chunker import chunk_text
from rag.embedder import embed_text, embed_query

_collection = None


def get_collection():
    global _collection
    if _collection is not None:
        return _collection

    client = chromadb.PersistentClient(path=config.CHROMA_PATH)
    try:
        _collection = client.get_collection(config.COLLECTION_NAME)
        if _collection.count() > 0:
            return _collection
    except Exception:
        pass

    _collection = _build_vector_db(client)
    return _collection


def _build_vector_db(client):
    try:
        client.delete_collection(config.COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(config.COLLECTION_NAME)

    chunk_id = 0
    for filename, text in load_documents():
        for chunk in chunk_text(text):
            if not chunk.strip():
                continue
            collection.add(
                ids=[str(chunk_id)],
                embeddings=[embed_text(chunk)],
                documents=[chunk],
                metadatas=[{"source": filename}],
            )
            chunk_id += 1

    print(f"Vector DB built: {chunk_id} chunks")
    return collection


def retrieve_context(query, top_k=config.TOP_K):
    """Returns a list of {text, source} dicts for the top matching chunks."""
    collection = get_collection()
    results = collection.query(query_embeddings=[embed_query(query)], n_results=top_k)

    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({"text": doc, "source": meta["source"]})
    return chunks