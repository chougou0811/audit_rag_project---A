from dataclasses import dataclass


@dataclass
class AuditDocumentMetadata:
    source: str
    doc_type: str
    department: str
    year: str
    operator: str
    chunk_id: int
