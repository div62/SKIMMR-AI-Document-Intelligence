import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

def create_llm():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Gemini API key not found!")
    client = genai.Client(api_key=api_key)
    return client

def generate_answer(client, question, context):
    prompt = f"""
    You are SKIMMR, an intelligent document assistant.
    Use ONLY the information in the document context.
    You may summarize, list, group, or write questions and answers
    based on that context when the user asks for them.
    The context may be only part of the document. If it looks
    incomplete for the request, say so briefly.
    Only say the document does not contain the answer when the
    context has nothing relevant to the question.
    Document Context:
    {context}
    User Question:
    {question}
    Answer:
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    return response.text

def rewrite_question(client, question, chat_history):
    if not chat_history:
        return question
    history = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in chat_history
    )
    prompt = f"""
    You are a question rewriting assistant.
    Rewrite the user's latest question into a standalone question
    using the conversation history.
    Do not answer the question.
    If the question is already clear, return it unchanged.
    Return only the rewritten question.
    Conversation History:
    {history}
    Latest Question:
    {question}
    Rewritten Question:
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    return response.text.strip()
