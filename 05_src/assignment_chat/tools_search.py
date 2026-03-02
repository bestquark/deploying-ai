"""Service 2: Semantic Search — Uses ChromaDB with file persistence."""

import chromadb
from pathlib import Path
from langchain_core.tools import tool

CHROMA_PATH = str(Path(__file__).parent / "data" / "chroma_db")
COLLECTION_NAME = "knowledge_base"


def _get_collection():
    """Return the ChromaDB collection (lazy-loaded)."""
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_collection(COLLECTION_NAME)


@tool
def search_knowledge_base(query: str) -> str:
    """Search the professor's curated knowledge base of documents.

    The knowledge base contains G. K. Chesterton's 'The Innocence of Father
    Brown' and a compendium of common science misconceptions. Use this tool
    when users ask questions about literature, philosophy, science, common
    misconceptions, or related general-knowledge topics.

    Args:
        query: The question or topic to search for.
    """
    try:
        collection = _get_collection()
        results = collection.query(query_texts=[query], n_results=3)

        if not results["documents"] or not results["documents"][0]:
            return "No relevant passages found in the knowledge base."

        passages = []
        for i, (doc, meta) in enumerate(
            zip(results["documents"][0], results["metadatas"][0]), 1
        ):
            source = meta.get("source", "Unknown")
            passages.append(f"[Passage {i} — source: {source}]\n{doc}")

        return "\n\n---\n\n".join(passages)

    except Exception as e:
        return f"Error searching knowledge base: {e}"
