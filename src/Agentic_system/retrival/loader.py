"""Load PDFs and split text using LangChain (PyPDFLoader + RecursiveCharacterTextSplitter)."""

from pathlib import Path
import re

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def clean_text(text: str) -> str:
    """Clean extra spaces and broken hyphenated line breaks from PDF text."""
    text = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def format_book_title(pdf_path: Path) -> str:
    """Convert a filename like `the_age_of_reason.pdf` into `The Age Of Reason`."""
    words = pdf_path.stem.replace("_", " ").replace("-", " ").split()
    return " ".join(w.capitalize() for w in words)


def load_and_split_pdf(
    pdf_path: str | Path,
    category: str,
    chunk_size: int = 1500,
    chunk_overlap: int = 180,
) -> list[Document]:
    """Load a PDF with LangChain PyPDFLoader and split it into page-aware chunks."""
    path = Path(pdf_path)
    book_title = format_book_title(path)

    # 1. Load all pages using LangChain
    raw_pages = PyPDFLoader(str(path)).load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", "؟ ", "! ", "? ", " ", ""],
    )

    chunks: list[Document] = []
    chunk_counter = 0

    for page_doc in raw_pages:
        text = clean_text(page_doc.page_content)
        if len(text) < 40:
            continue

        page_num = int(page_doc.metadata.get("page", 0)) + 1
        pieces = splitter.split_text(text)

        for piece_idx, piece in enumerate(pieces):
            if len(piece) < 40:
                continue
            chunk_counter += 1
            chunks.append(
                Document(
                    page_content=piece,
                    metadata={
                        "id": f"{category}::{path.name}::p{page_num}::c{piece_idx}",
                        "book_title": book_title,
                        "category": category,
                        "file_name": path.name,
                        "page_start": page_num,
                        "page_end": page_num,
                        "chunk_index": chunk_counter,
                    },
                )
            )

    return chunks


def split_large_documents(
    docs: list[Document],
    chunk_size: int = 550,
    chunk_overlap: int = 100,
    size_threshold: int = 650,
) -> list[Document]:
    """Dynamic Stage-2 chunking: split large retrieved documents into smaller chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", "؟ ", "! ", "? ", " ", ""],
    )

    focused_chunks: list[Document] = []
    for doc in docs:
        text = doc.page_content.strip()
        if not text:
            continue

        # Only split if the retrieved document is larger than the threshold
        pieces = splitter.split_text(text) if len(text) > size_threshold else [text]
        was_rechunked = len(pieces) > 1

        for idx, piece in enumerate(pieces):
            if len(piece) < 30:
                continue
            meta = dict(doc.metadata)
            meta["sub_chunk_index"] = idx
            meta["was_rechunked"] = was_rechunked
            focused_chunks.append(Document(page_content=piece, metadata=meta))

    return focused_chunks
