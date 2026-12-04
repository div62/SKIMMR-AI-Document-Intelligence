import hashlib
import uuid

from langchain_chroma import Chroma

from src.embeddings import create_embedding_model


def create_vector_store(chunks):
    embedding_model = create_embedding_model()
    ids = []
    for index, chunk in enumerate(chunks):
        source = chunk.metadata.get("source", "unknown")
        page = chunk.metadata.get("page", "unknown")
        unique_text = f"{source}_{page}_{index}_{chunk.page_content}"
        ids.append(hashlib.sha256(unique_text.encode("utf-8")).hexdigest())

    # Every build gets its own collection. The old code wrote to one
    # persistent collection ("chroma_db"), so chunks from removed PDFs
    # kept answering questions and re-adding existing IDs could collide.
    return Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        ids=ids,
        collection_name=f"skimmr_{uuid.uuid4().hex}",
    )


def delete_vector_store(vector_store):
    try:
        vector_store.delete_collection()
    except Exception:
        pass
