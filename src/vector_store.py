import hashlib
from langchain_chroma import Chroma
from src.embeddings import create_embedding_model
def create_vector_store(chunks):
    embedding_model = create_embedding_model()
    ids = []
    for index, chunk in enumerate(chunks):
        source = chunk.metadata.get("source", "unknown")
        page = chunk.metadata.get("page", "unknown")
        unique_text = (
            f"{source}_{page}_{index}_{chunk.page_content}"
        )
        chunk_id = hashlib.sha256(
            unique_text.encode("utf-8")
        ).hexdigest()
        ids.append(chunk_id)
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        ids=ids,
        persist_directory="chroma_db",
        collection_name="skimmr_documents"
    )

    return vector_store