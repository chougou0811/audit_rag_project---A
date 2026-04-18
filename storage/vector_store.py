from langchain_chroma import Chroma
from langchain_core.documents import Document
import config


class VectorStoreService:
    def __init__(self, embedding):
        config.ensure_directories()
        self.embedding = embedding
        self.vector_store = Chroma(
            collection_name=config.COLLECTION_NAME,
            embedding_function=self.embedding,
            persist_directory=str(config.VECTOR_DB_DIR),
        )

    def _build_chroma_filter(self, filters: dict) -> dict | None:
        """
        核心翻译引擎：将前端传来的业务字典，转换为 Chroma 支持的过滤语法
        """
        if not filters:
            return None

        # 1. 过滤掉无效条件（如前端传了空值，或者选择了"全部"）
        clean_filters = {}
        for k, v in filters.items():
            if v is not None and v != "" and v not in ["全部", "不限"]:
                clean_filters[k] = v

        if not clean_filters:
            return None

        # 2. 单一条件直接返回 {key: value}
        if len(clean_filters) == 1:
            return clean_filters

        # 3. 多条件必须组装成 Chroma 要求的 $and 格式
        # 例如: {"$and": [{"year": {"$eq": "2025"}}, {"geographic_scope": {"$eq": "四川省"}}]}
        and_conditions = [{k: {"$eq": v}} for k, v in clean_filters.items()]
        return {"$and": and_conditions}

    def get_retriever(self, filters: dict = None):
        """支持过滤的 retriever 获取方法"""
        search_kwargs = {"k": config.RETRIEVAL_TOP_K}
        chroma_filter = self._build_chroma_filter(filters)

        # 如果有过滤条件，则注入到检索参数中
        if chroma_filter:
            search_kwargs["filter"] = chroma_filter

        return self.vector_store.as_retriever(search_kwargs=search_kwargs)

    def add_texts(self, texts: list[str], metadatas: list[dict]) -> None:
        self.vector_store.add_texts(texts=texts, metadatas=metadatas)

    def count(self) -> int:
        return self.vector_store._collection.count()

    def search_with_relevance(self, query: str, filters: dict = None) -> list[tuple[Document, float]]:
        """
        核心检索方法：先按照 filters 进行标签漏斗过滤，再进行语义相似度计算
        """
        # 调用翻译引擎生成底层 filter
        chroma_filter = self._build_chroma_filter(filters)

        # 将 filter 参数传入相似度搜索
        results = self.vector_store.similarity_search_with_score(
            query,
            k=config.RETRIEVAL_TOP_K,
            filter=chroma_filter
        )

        filtered_results = []
        for document, score in results:
            if score <= config.RETRIEVAL_MAX_DISTANCE:
                filtered_results.append((document, score))
        return filtered_results