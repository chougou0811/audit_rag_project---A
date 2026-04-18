from storage.vector_store import VectorStoreService


class AuditRetriever:
    def __init__(self, vector_store_service: VectorStoreService):
        self.vector_store_service = vector_store_service

    def get_relevant_documents(self, query: str):
        retriever = self.vector_store_service.get_retriever()
        return retriever.invoke(query)
