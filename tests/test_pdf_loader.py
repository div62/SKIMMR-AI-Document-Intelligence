from src.pdf_loader import load_pdf, display_pdf_info
pdf_path = "data/documents/test.pdf"
documents = load_pdf(pdf_path)

display_pdf_info(documents)

print("\nFirst Page Preview:")
print(documents[0].page_content[:500])