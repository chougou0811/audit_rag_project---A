from dataclasses import dataclass, field


@dataclass
class CitationItem:
    source: str
    doc_type: str
    summary: str
    department: str = "未知部门"
    year: str = "未知年度"
    chunk_id: int | None = None
    page: int | None = None


@dataclass
class AuditAnswer:
    answer: str
    citations: list[CitationItem] = field(default_factory=list)
