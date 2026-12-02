from pathlib import Path
from src.pdf_loader import load_pdf
from src.text_splitter import split_documents
from src.llm import create_llm, generate_answer, rewrite_question
from src.vector_store import create_vector_store

def build_rag_pipeline(pdf_paths):
    if isinstance(pdf_paths, str):
        pdf_paths = [pdf_paths]
    all_documents = []
    for pdf_path in pdf_paths:
        documents = load_pdf(pdf_path)
        all_documents.extend(documents)
    chunks = split_documents(all_documents)
    vector_store = create_vector_store(chunks)
    return vector_store
def retrieve_relevant_chunks(vector_store, question, k=3):
    results = vector_store.similarity_search(
        question,
        k=k
    )
    return results

def ask_question(vector_store, question, chat_history=None):
    if chat_history is None:
        chat_history = []
    client = create_llm()
    rewritten_question = rewrite_question(client, question, chat_history)
    relevant_chunks = retrieve_relevant_chunks(vector_store, rewritten_question, k=3)
    if not relevant_chunks:
        return {
            "answer": "No relevant information found.",
            "sources": [],
            "rewritten_question": rewritten_question
        }
    context_parts = []
    for chunk in relevant_chunks:
        filename = Path(chunk.metadata.get("source", "Unknown")).name
        page = chunk.metadata.get("page", "Unknown")
        context_parts.append(f"Source: {filename}, Page: {page}\n{chunk.page_content}")
    context = "\n\n".join(context_parts)
    answer = generate_answer(client, rewritten_question, context)
    sources = []
    for chunk in relevant_chunks:
        source = {
            "pdf": Path(chunk.metadata.get("source", "Unknown")).name,
            "page": chunk.metadata.get("page", "Unknown")
        }
        if source not in sources:
            sources.append(source)
    return {
        "answer": answer,
        "sources": sources,
        "rewritten_question": rewritten_question
    }