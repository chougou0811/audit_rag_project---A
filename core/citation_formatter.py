from langchain_core.documents import Document

from domain.answer_schema import CitationItem


def format_documents_for_prompt(documents: list[Document]) -> str:
    if not documents:
        return "无可用参考资料。"

    parts = []
    for index, document in enumerate(documents, start=1):
        parts.append(
            f"[{index}] 内容: {document.page_content}\n"
            f"[{index}] 元数据: {document.metadata}"
        )
    return "\n\n".join(parts)


def _build_summary(text: str, limit: int = 120) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 3] + "..."


def extract_citations(documents: list[Document]) -> list[CitationItem]:
    citations: list[CitationItem] = []
    for document in documents:
        metadata = document.metadata
        citations.append(
            CitationItem(
                source=metadata.get("source", "未知来源"),
                doc_type=metadata.get("doc_type", "未分类"),
                summary=_build_summary(document.page_content),
                department=metadata.get("department", "未知部门"),
                year=metadata.get("year", "未知年度"),
                chunk_id=metadata.get("chunk_id"),
                page=metadata.get("page"),
            )
        )
    return citations
