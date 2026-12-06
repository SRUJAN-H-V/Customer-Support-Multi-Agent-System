import os

from dotenv import load_dotenv
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

from rag.document_loader import (
    load_documents,
    split_documents
)

load_dotenv()

CHROMA_DB_PATH = os.getenv(
    "CHROMA_DB_PATH", "./chroma_db"
)

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL", "http://localhost:11434"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "nomic-embed-text"
)

COLLECTION_NAME = "productcare_knowledge"


def get_embeddings():
    return OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL
    )


def get_vector_store():
    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DB_PATH,
        embedding_function=get_embeddings()
    )


def build_vector_store():
    documents = load_documents()
    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No document chunks found.")

    vector_store = get_vector_store()

    # Remove old indexed data to prevent duplicates
    vector_store.delete_collection()

    vector_store = get_vector_store()

    vector_store.add_documents(chunks)

    print("\nVector database created successfully.")
    print(f"Total indexed chunks: {len(chunks)}")

    return vector_store


def retrieve_documents(query, k=4):
    vector_store = get_vector_store()

    results = vector_store.similarity_search(
        query,
        k=k
    )

    return results


def format_context(documents):
    context = []

    for document in documents:
        source = document.metadata["source"]
        page = document.metadata["page"]

        context.append(
            f"Source: {source}, Page {page}\n"
            f"{document.page_content}"
        )

    return "\n\n".join(context)


if __name__ == "__main__":
    build_vector_store()