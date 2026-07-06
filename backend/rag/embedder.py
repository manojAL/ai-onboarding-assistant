from sentence_transformers import SentenceTransformer
import config

_model = None


def get_model():
    """Load the embedding model once and reuse it (loading is slow)."""
    global _model
    if _model is None:
        _model = SentenceTransformer(config.EMBED_MODEL)
    return _model


def embed_text(text):
    return get_model().encode(text).tolist()


def embed_query(query):
    # BGE models expect this prefix on search queries (not on stored docs)
    prefixed = f"Represent this sentence for searching relevant passages: {query}"
    return get_model().encode(prefixed).tolist()