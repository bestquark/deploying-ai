"""Service 1: Book Search — Uses the Open Library API as backend."""

import requests
from langchain_core.tools import tool


@tool
def search_books(query: str) -> str:
    """Search for books using the Open Library catalog.

    Use this tool when users ask about books, authors, literary works,
    publications, or want book recommendations.

    Args:
        query: The search query — a book title, author name, or topic.
    """
    try:
        response = requests.get(
            "https://openlibrary.org/search.json",
            params={"q": query, "limit": 5},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        if not data.get("docs"):
            return f"No books found for query: '{query}'"

        results = []
        for book in data["docs"][:5]:
            title = book.get("title", "Unknown Title")
            authors = ", ".join(book.get("author_name", ["Unknown Author"]))
            year = book.get("first_publish_year", "Unknown Year")
            subjects = (
                ", ".join(book.get("subject", [])[:5])
                if book.get("subject")
                else "Not specified"
            )
            results.append(
                f"Title: {title}\n"
                f"Author(s): {authors}\n"
                f"First Published: {year}\n"
                f"Subjects: {subjects}"
            )

        num_found = data.get("numFound", 0)
        header = f"Found {num_found} results for '{query}'. Top {len(results)}:\n\n"
        return header + "\n\n---\n\n".join(results)

    except requests.RequestException as e:
        return f"Error searching for books: {e}"
