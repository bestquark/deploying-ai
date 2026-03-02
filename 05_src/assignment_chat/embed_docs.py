"""One-time script to build ChromaDB embeddings from project documents.

Reads documents from 05_src/documents/, chunks them with
RecursiveCharacterTextSplitter, and stores the embeddings in a
ChromaDB persistent database at assignment_chat/data/chroma_db/.

Uses ChromaDB's default embedding function (all-MiniLM-L6-v2 via
sentence-transformers). The model is downloaded automatically on
first run.

Usage
-----
    cd 05_src
    python -m assignment_chat.embed_docs
"""

import re as _re
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path

DOCS_PATH = Path(__file__).parent.parent / "documents"
CHROMA_PATH = str(Path(__file__).parent / "data" / "chroma_db")
COLLECTION_NAME = "knowledge_base"


def _load_text(filepath: Path) -> str:
    return filepath.read_text(encoding="utf-8")


def _load_html(filepath: Path) -> str:
    """Strip HTML tags and return plain text."""
    raw = filepath.read_text(encoding="utf-8", errors="ignore")
    text = _re.sub(r"<script[^>]*>.*?</script>", "", raw, flags=_re.DOTALL)
    text = _re.sub(r"<style[^>]*>.*?</style>", "", text, flags=_re.DOTALL)
    text = _re.sub(r"<[^>]+>", " ", text)
    text = _re.sub(r"\s+", " ", text).strip()
    return text


def main():
    print(f"Documents directory: {DOCS_PATH}")
    print(f"ChromaDB output:     {CHROMA_PATH}")

    documents: list[tuple[str, str]] = []

    # 1. Chesterton
    p = DOCS_PATH / "chesterton.txt"
    if p.exists():
        t = _load_text(p)
        documents.append(("chesterton.txt", t))
        print(f"  Loaded chesterton.txt ({len(t):,} chars)")

    # 2. Science misconceptions
    p = DOCS_PATH / "List of common misconceptions about science.htm"
    if p.exists():
        t = _load_html(p)
        documents.append(("science_misconceptions.htm", t))
        print(f"  Loaded science_misconceptions ({len(t):,} chars)")

    if not documents:
        print("No documents found!")
        return

    # Chunk
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    all_chunks: list[str] = []
    all_ids: list[str] = []
    all_meta: list[dict] = []

    for source, text in documents:
        chunks = splitter.split_text(text)
        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            all_ids.append(f"{source}_{i}")
            all_meta.append({"source": source, "chunk_index": i})
        print(f"  Split '{source}' into {len(chunks)} chunks")

    # Store in ChromaDB
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(COLLECTION_NAME)

    batch_size = 100
    for i in range(0, len(all_chunks), batch_size):
        end = min(i + batch_size, len(all_chunks))
        collection.add(
            documents=all_chunks[i:end],
            ids=all_ids[i:end],
            metadatas=all_meta[i:end],
        )
        print(f"  Added batch {i // batch_size + 1} ({end - i} chunks)")

    print(f"\nDone! Embedded {len(all_chunks)} total chunks into '{COLLECTION_NAME}'")
    print(f"ChromaDB stored at: {CHROMA_PATH}")


if __name__ == "__main__":
    main()
