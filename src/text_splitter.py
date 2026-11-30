from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents, chunk_size=500, chunk_overlap=50):

    # Create text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    # Divide documents into smaller chunks
    chunks = text_splitter.split_documents(documents)

    return chunks


def display_chunk_info(chunks):

    print(f"Total Chunks: {len(chunks)}")

    for index, chunk in enumerate(chunks):

        print(f"\nChunk Number: {index + 1}")
        print(f"Characters: {len(chunk.page_content)}")
        print(f"Page Number: {chunk.metadata.get('page', 'Unknown')}")

    print("\nText chunking completed successfully!")