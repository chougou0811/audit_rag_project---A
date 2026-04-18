from langchain_core.documents import Document

from core.citation_formatter import extract_citations, format_documents_for_prompt


def test_format_documents_for_prompt_includes_content_and_metadata():
    documents = [
        Document(
            page_content="Inventory monitoring requires periodic counts.",
            metadata={"source": "demo.txt", "doc_type": "policy", "year": "2026"},
        )
    ]

    formatted = format_documents_for_prompt(documents)

    assert "[1]" in formatted
    assert "Inventory monitoring" in formatted
    assert "demo.txt" in formatted


def test_extract_citations_returns_metadata_summary():
    documents = [
        Document(
            page_content="Inventory monitoring requires periodic counts and documented approvals.",
            metadata={
                "source": "demo.txt",
                "doc_type": "policy",
                "department": "audit",
                "year": "2026",
                "chunk_id": 2,
            },
        )
    ]

    citations = extract_citations(documents)

    assert len(citations) == 1
    assert citations[0].source == "demo.txt"
    assert citations[0].chunk_id == 2
