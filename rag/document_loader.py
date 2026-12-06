import os
from pathlib import Path

from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

DOCUMENTS_PATH = Path(
    os.getenv("DOCUMENTS_PATH", "./documents")
)


def load_documents():
    documents = []

    pdf_files = sorted(DOCUMENTS_PATH.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError("No PDF documents found.")

    for pdf_file in pdf_files:
        reader = PdfReader(pdf_file)

        print(f"Loading: {pdf_file.name}")

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text()

            if text and text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": pdf_file.name,
                            "page": page_number
                        }
                    )
                )

    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100
    )

    return splitter.split_documents(documents)


if __name__ == "__main__":
    documents = load_documents()
    chunks = split_documents(documents)

    print(f"\nTotal pages loaded: {len(documents)}")
    print(f"Total chunks created: {len(chunks)}")

    for chunk in chunks:
        print("\nSource:", chunk.metadata["source"])
        print("Page:", chunk.metadata["page"])
        print(chunk.page_content[:200])