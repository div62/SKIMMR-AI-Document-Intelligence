from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings


@lru_cache(maxsize=1)
def create_embedding_model():
    # Cached so the sentence-transformers model loads once per app session,
    # not once per document upload or rebuild.
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )


def generate_embeddings(chunks):
    embedding_model = create_embedding_model()
    texts = [chunk.page_content for chunk in chunks]
    return embedding_model.embed_documents(texts)
