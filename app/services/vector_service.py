import os
from typing import Any
from langchain_qdrant import QdrantVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from qdrant_client import QdrantClient
from pydantic import SecretStr
from app.core.config import settings


def get_vector_store(collection_name: str = "documents") -> QdrantVectorStore:
    """Initialize and return the Qdrant vector store with Gemini embeddings."""
    embedding_key: str | None = settings.gemini_api_key

    print(f"DEBUG: embedding_key from settings: {embedding_key}")
    print(f"DEBUG: GOOGLE_API_KEY from os.getenv (before set): {os.getenv("GOOGLE_API_KEY")}")

    # Set GOOGLE_API_KEY environment variable if not already set
    # This is often used by GoogleGenerativeAIEmbeddings
    if embedding_key and not os.getenv("GOOGLE_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = embedding_key

    print(f"DEBUG: GOOGLE_API_KEY from os.getenv (after set): {os.getenv("GOOGLE_API_KEY")}")

    # GoogleGenerativeAIEmbeddings expects 'api_key' as SecretStr or str
    # If using SecretStr, ensure it's converted if the library doesn't handle it automatically
    # However, setting the environment variable is often sufficient and cleaner.
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2-preview",
        api_key=SecretStr(embedding_key) if embedding_key else None
    )
    
    client = QdrantClient(
        url=str(settings.qdrant_url),
        api_key=settings.qdrant_api_key,
    )
    
    vector_store = QdrantVectorStore(
        client=client,
        collection_name=collection_name,
        embedding=embeddings,
    )
    return vector_store


def store_vectors(texts: list[str], metadatas: list[dict[str, Any]] | None = None) -> None:
    """Store text chunks in the Qdrant vector store."""
    store = get_vector_store()
    store.add_texts(texts, metadatas=metadatas)


def retrieve_context(query: str, top_k: int = 5) -> str:
    """Retrieve relevant document chunks for a given query."""
    store = get_vector_store()
    results = store.similarity_search(query, k=top_k)
    return "\n\n".join([doc.page_content for doc in results])
