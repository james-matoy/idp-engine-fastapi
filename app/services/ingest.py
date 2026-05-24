from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .vector_service import store_vectors

def process_and_store_documents(file_path: str):
    """Load a local text file, split it into chunks, and store vectors."""
    text = Path(file_path).read_text(encoding="utf-8")

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    texts = text_splitter.split_text(text)

    metadatas = [{"source": file_path, "chunk_id": i} for i in range(len(texts))]

    store_vectors(texts=texts, metadatas=metadatas)
    print(f"Stored {len(texts)} chunks successfully.")

# Run it once
# process_and_store_documents("your_data.txt")