from src.pdf_loader import load_pdf
from src.text_splitter import split_documents, display_chunk_info


# Load our working PDF
pdf_path = "data/documents/test.pdf"

documents = load_pdf(pdf_path)

# Split PDF into chunks
chunks = split_documents(
    documents,
    chunk_size=50,
    chunk_overlap=10
)

# Display chunk information
display_chunk_info(chunks)


# Preview first chunk
print("\nFirst Chunk Preview:")
print(chunks[0].page_content)