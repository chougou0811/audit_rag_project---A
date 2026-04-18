from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_core.runnables.history import RunnableWithMessageHistory

from core.citation_formatter import extract_citations, format_documents_for_prompt
from core.embeddings import build_embedding_model
from core.llm import build_chat_model
from core.prompt_builder import build_audit_prompt
from domain.answer_schema import AuditAnswer
from file_history_store import get_history
from storage.vector_store import VectorStoreService


class AuditRagService:
    def __init__(self):
        self.vector_service = VectorStoreService(build_embedding_model())
        self.prompt_template = build_audit_prompt()
        self.chat_model = build_chat_model()
        self.chain = self._build_chain()

    def _build_chain(self):
        def retrieve_documents(payload: dict):
            query = payload["input"]
            results = self.vector_service.search_with_relevance(query)
            return [document for document, _ in results]

        def prepare_prompt_payload(payload: dict) -> dict:
            documents = payload["context"]
            return {
                "input": payload["input"]["input"],
                "history": payload["input"]["history"],
                "context": format_documents_for_prompt(documents),
            }

        chain = (
            {
                "input": RunnablePassthrough(),
                "context": RunnableLambda(retrieve_documents),
            }
            | RunnableLambda(prepare_prompt_payload)
            | self.prompt_template
            | self.chat_model
            | StrOutputParser()
        )

        return RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key="input",
            history_messages_key="history",
        )

    def ask(self, question: str, session_config: dict) -> dict:
        search_results = self.vector_service.search_with_relevance(question)
        documents = [document for document, _ in search_results]
        if not documents:
            empty_answer = AuditAnswer(
                answer="结论：\n知识库中没有检索到足够相关的资料。\n\n依据：\n当前没有通过相关性阈值的文档片段支持回答。\n\n风险提示：\n请先上传更相关的文档，或把问题改得更具体。\n\n参考来源：\n无",
                citations=[],
            )
            return {
                "answer": empty_answer.answer,
                "citations": empty_answer.citations,
                "hit_count": 0,
            }

        try:
            answer = self.chain.invoke({"input": question}, session_config)
        except Exception as exc:
            error_answer = AuditAnswer(
                answer=(
                    "结论：\n当前无法完成回答生成。\n\n"
                    f"依据：\n模型调用时报错：{exc}\n\n"
                    "风险提示：\n请检查模型配置、API Key 或网络连通性。\n\n"
                    "参考来源：\n"
                    + "".join(f"[{index}]" for index, _ in enumerate(documents, start=1))
                ),
                citations=extract_citations(documents),
            )
            return {
                "answer": error_answer.answer,
                "citations": error_answer.citations,
                "hit_count": len(documents),
            }

        audit_answer = AuditAnswer(answer=answer, citations=extract_citations(documents))
        return {
            "answer": audit_answer.answer,
            "citations": audit_answer.citations,
            "hit_count": len(documents),
        }
