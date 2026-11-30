from langchain_community.document_loaders import PyPDFLoader
from pathlib import Path
def load_pdf(file_path):
    pdf_path = Path(file_path)
    if not pdf_path.exists():
        raise FileNotFoundError("PDF file not found!")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported!")
    loader = PyPDFLoader(str(pdf_path))
    documents = loader.load()
    for document in documents:
        document.metadata["page"] += 1
    return documents
def display_pdf_info(documents):
    print(f"Total Pages: {len(documents)}")
    for document in documents:
        page_number = document.metadata["page"]
        text = document.page_content
        print(f"\nPage Number: {page_number}")
        print(f"Extracted Characters: {len(text)}")
    print("\nPDF processing completed successfully!")