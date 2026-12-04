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
        all_documents.extend(load_pdf(pdf_path))
    chunks = split_documents(all_documents)
    return create_vector_store(chunks)


def retrieve_relevant_chunks(vector_store, question, k=3):
    return vector_store.similarity_search(question, k=k)


def ask_question(vector_store, question, chat_history=None, k=3):
    if chat_history is None:
        chat_history = []
    client = create_llm()
    # Only the most recent turns are needed to resolve follow-up questions.
    rewritten_question = rewrite_question(client, question, chat_history[-6:])
    relevant_chunks = retrieve_relevant_chunks(vector_store, rewritten_question, k=k)
    if not relevant_chunks:
        return {
            "answer": "No relevant information found.",
            "sources": [],
            "rewritten_question": rewritten_question,
        }

    context_parts = []
    sources = []
    for chunk in relevant_chunks:
        name = Path(chunk.metadata.get("source", "Unknown")).name
        page = chunk.metadata.get("page", "Unknown")
        context_parts.append(f"Source: {name}, Page: {page}\n{chunk.page_content}")
        # One source card per retrieved chunk, with the text the GUI shows
        # in the excerpt and in "Inspect source".
        sources.append({"name": name, "page": page, "text": chunk.page_content})

    answer = generate_answer(client, rewritten_question, "\n\n".join(context_parts))
    return {
        "answer": answer,
        "sources": sources,
        "rewritten_question": rewritten_question,
    }
