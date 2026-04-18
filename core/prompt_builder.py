from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def build_audit_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你是审计知识助手，只能依据给定参考资料回答。"
                "如果资料不足，请明确写出“不足以判断”，不要编造制度、条款、年份或结论。"
                "回答必须严格使用以下中文结构和标题，不要改标题名称：\n"
                "结论：\n"
                "依据：\n"
                "风险提示：\n"
                "参考来源：\n"
                "其中：\n"
                "1. 结论部分先给简明判断。\n"
                "2. 依据部分只总结检索到的关键信息。\n"
                "3. 风险提示部分说明审计关注点；若无明确风险，也要写“暂未发现额外风险提示”。\n"
                "4. 参考来源部分只写引用编号，如“[1][2]”。不要在这里重复展开内容。\n"
                "参考资料如下：{context}",
            ),
            ("system", "以下是用户的历史对话："),
            MessagesPlaceholder("history"),
            ("user", "请回答这个审计问题：{input}"),
        ]
    )
