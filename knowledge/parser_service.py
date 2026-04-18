from io import BytesIO
import zipfile
from xml.etree import ElementTree as ET

class ParserService:
    def parse_uploaded_file(self, uploaded_file) -> str:
        file_name = uploaded_file.name.lower()
        raw_bytes = uploaded_file.getvalue()

        if file_name.endswith(".txt"):
            return raw_bytes.decode("utf-8")

        if file_name.endswith(".pdf"):
            try:
                from pypdf import PdfReader
            except ModuleNotFoundError as exc:
                raise ModuleNotFoundError("缺少依赖 pypdf，请先安装后再上传 PDF 文件。") from exc
            reader = PdfReader(BytesIO(raw_bytes))
            return "\n".join(page.extract_text() or "" for page in reader.pages)

        if file_name.endswith(".docx"):
            try:
                from docx import Document as DocxDocument
            except ModuleNotFoundError as exc:
                raise ModuleNotFoundError("缺少依赖 python-docx，请先安装后再上传 DOCX 文件。") from exc
            return self._parse_docx_bytes(raw_bytes, DocxDocument)

        raise ValueError(f"Unsupported file type: {uploaded_file.name}")

    def _parse_docx_bytes(self, raw_bytes: bytes, docx_document_class) -> str:
        document = docx_document_class(BytesIO(raw_bytes))

        paragraph_texts = [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text and paragraph.text.strip()
        ]

        table_texts = []
        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text and cell.text.strip())
                if row_text:
                    table_texts.append(row_text)

        combined_texts = paragraph_texts + table_texts
        if combined_texts:
            return "\n".join(combined_texts)

        # Some government/official DOCX files store visible text in lower-level XML
        # structures that python-docx paragraphs/tables do not expose cleanly.
        return self._extract_docx_xml_text(raw_bytes)

    def _extract_docx_xml_text(self, raw_bytes: bytes) -> str:
        namespaces = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        with zipfile.ZipFile(BytesIO(raw_bytes)) as archive:
            document_xml = archive.read("word/document.xml")

        root = ET.fromstring(document_xml)
        texts = []
        for text_node in root.findall(".//w:t", namespaces):
            if text_node.text and text_node.text.strip():
                texts.append(text_node.text.strip())

        if not texts:
            return ""

        # Reconstruct a readable plain-text stream from XML text nodes.
        lines = []
        buffer = []
        punctuation = set("，。；：！？,.!?、】【()（）《》“”\"'、")

        for token in texts:
            if buffer:
                prev = buffer[-1]
                if token in punctuation or prev.endswith(tuple("（《“")):
                    buffer.append(token)
                elif len(token) == 1 and token not in punctuation:
                    buffer.append(token)
                else:
                    lines.append("".join(buffer))
                    buffer = [token]
            else:
                buffer = [token]

        if buffer:
            lines.append("".join(buffer))

        # Remove consecutive duplicates caused by repeated XML runs.
        deduped_lines = []
        for line in lines:
            if not deduped_lines or deduped_lines[-1] != line:
                deduped_lines.append(line)

        return "\n".join(deduped_lines)
