import json

import config
from knowledge.cleaning_service import CleaningService
from knowledge.dedup_service import DedupService
from knowledge.metadata_service import MetadataService
from knowledge.parser_service import ParserService
from knowledge.splitter_service import SplitterService
from storage.doc_store import save_uploaded_file
from storage.vector_store import VectorStoreService
from core.embeddings import build_embedding_model


class IngestService:
    def __init__(self):
        config.ensure_directories()
        self.parser_service = ParserService()
        self.cleaning_service = CleaningService()
        self.splitter_service = SplitterService()
        self.metadata_service = MetadataService()
        self.dedup_service = DedupService()
        self.vector_store_service = VectorStoreService(build_embedding_model())

    def ingest_uploaded_file(self, uploaded_file, extra_metadata: dict) -> dict:
        try:
            text = self.parser_service.parse_uploaded_file(uploaded_file)
        except (ModuleNotFoundError, ValueError) as exc:
            return {
                "status": "error",
                "filename": uploaded_file.name,
                "message": str(exc),
            }

        cleaning_result = self.cleaning_service.clean_text(text)
        text = cleaning_result["cleaned_text"]

        if not text:
            return {
                "status": "error",
                "filename": uploaded_file.name,
                "message": "文档解析结果为空，未执行入库。",
            }

        content_md5 = self.dedup_service.calculate_md5(text)
        if self._is_duplicate(content_md5):
            return {
                "status": "skipped",
                "filename": uploaded_file.name,
                "message": "检测到重复内容，已跳过入库。",
                "content_md5": content_md5,
            }

        chunks = self.splitter_service.split_text(text)

        metadatas = [
            self.metadata_service.build_metadata(uploaded_file.name, extra_metadata, chunk_index)
            for chunk_index, _ in enumerate(chunks, start=1)
        ]

        save_path = save_uploaded_file(uploaded_file)
        try:
            self.vector_store_service.add_texts(chunks, metadatas)
        except Exception as exc:
            return {
                "status": "error",
                "filename": uploaded_file.name,
                "message": f"写入向量库失败：{exc}",
            }
        self._append_file_index(
            {
                "filename": uploaded_file.name,
                "saved_path": str(save_path),
                "content_md5": content_md5,
                "chunk_count": len(chunks),
                "metadata": extra_metadata,
            }
        )

        return {
            "status": "success",
            "filename": uploaded_file.name,
            "chunk_count": len(chunks),
            "content_md5": content_md5,
            "saved_path": str(save_path),
            "cleaning_stats": cleaning_result["stats"],
        }

    def _is_duplicate(self, content_md5: str) -> bool:
        if not config.FILE_INDEX_PATH.exists():
            return False

        with open(config.FILE_INDEX_PATH, "r", encoding="utf-8") as file:
            try:
                records = json.load(file)
            except json.JSONDecodeError:
                records = []

        return any(record.get("content_md5") == content_md5 for record in records)

    def _append_file_index(self, item: dict) -> None:
        if config.FILE_INDEX_PATH.exists():
            with open(config.FILE_INDEX_PATH, "r", encoding="utf-8") as file:
                try:
                    data = json.load(file)
                except json.JSONDecodeError:
                    data = []
        else:
            data = []

        data.append(item)

        with open(config.FILE_INDEX_PATH, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
