from core.retriever import AuditRetriever


class _FakeRetriever:
    def invoke(self, query: str):
        return [{"query": query, "source": "mock_doc"}]


class _FakeVectorStoreService:
    def get_retriever(self):
        return _FakeRetriever()


def test_retriever_delegates_to_vector_store():
    retriever = AuditRetriever(_FakeVectorStoreService())

    results = retriever.get_relevant_documents("inventory control")

    assert results == [{"query": "inventory control", "source": "mock_doc"}]
