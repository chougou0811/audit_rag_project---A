import streamlit as st
import re

import config
from core.rag_chain import AuditRagService
from config import FILE_INDEX_PATH
from runtime_checks import get_runtime_status


SECTION_TITLES = ["结论", "依据", "风险提示", "参考来源"]


def humanize_citation_labels(text: str) -> str:
    return re.sub(r"\[(\d+)\]", r"来源\1", text)


def extract_cited_source_indexes(answer_text: str) -> set[int]:
    matches = re.findall(r"来源(\d+)", humanize_citation_labels(answer_text))
    return {int(match) for match in matches}


def parse_structured_answer(answer_text: str) -> dict[str, str]:
    answer_text = humanize_citation_labels(answer_text)
    sections = {title: "" for title in SECTION_TITLES}
    current_title = None

    for raw_line in answer_text.splitlines():
        line = raw_line.strip()
        matched_title = None
        for title in SECTION_TITLES:
            prefix = f"{title}："
            if line.startswith(prefix):
                matched_title = title
                content = line[len(prefix) :].strip()
                sections[title] = content
                current_title = title
                break

        if matched_title is not None:
            continue

        if current_title is not None:
            if sections[current_title]:
                sections[current_title] += "\n" + raw_line.strip()
            else:
                sections[current_title] = raw_line.strip()

    return sections


def render_qa_styles() -> None:
    st.markdown(
        """
<style>
.audit-banner {
    background: linear-gradient(90deg, #16324f, #24557a);
    color: #f5f1e8;
    border-radius: 14px;
    padding: 14px 18px;
    margin: 8px 0 18px 0;
    border-left: 6px solid #d8a25e;
}
.audit-card {
    border-radius: 16px;
    padding: 16px 18px;
    margin: 8px 0 14px 0;
    border: 1px solid rgba(22, 50, 79, 0.12);
}
.audit-card h4 {
    margin: 0 0 10px 0;
    font-size: 1.05rem;
}
.audit-card p {
    margin: 0;
    white-space: pre-wrap;
    line-height: 1.7;
}
.audit-card--conclusion {
    background: #eef7f2;
    border-left: 6px solid #2d6a4f;
}
.audit-card--basis {
    background: #f7f4ea;
    border-left: 6px solid #b08968;
}
.audit-card--risk {
    background: #fff1eb;
    border-left: 6px solid #bc6c25;
}
.audit-card--source {
    background: #eef4f8;
    border-left: 6px solid #457b9d;
}
.source-tag {
    display: inline-block;
    background: #16324f;
    color: #ffffff;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.82rem;
    margin-right: 8px;
}
</style>
""",
        unsafe_allow_html=True,
    )


def render_card(title: str, content: str, css_class: str) -> None:
    safe_content = content or "未提供内容。"
    st.markdown(
        f"""
<div class="audit-card {css_class}">
    <h4>{title}</h4>
    <p>{safe_content}</p>
</div>
""",
        unsafe_allow_html=True,
    )


def render_answer_sections(answer_text: str) -> None:
    sections = parse_structured_answer(answer_text)
    if not any(sections.values()):
        st.write(answer_text)
        return

    render_card("结论", sections["结论"], "audit-card--conclusion")

    left_col, right_col = st.columns(2)
    with left_col:
        render_card("依据", sections["依据"], "audit-card--basis")

    with right_col:
        render_card("风险提示", sections["风险提示"], "audit-card--risk")

    render_card("最终引用来源", sections["参考来源"] or "无", "audit-card--source")


def render_page() -> None:
    st.title("审计智能问答")
    render_qa_styles()
    runtime_status = get_runtime_status()
    has_index = FILE_INDEX_PATH.exists()

    if not has_index:
        st.warning("当前知识库还没有入库记录，建议先去上传页面导入文档。")
    if not runtime_status["dashscope_api_key"]:
        st.error("未检测到 `DASHSCOPE_API_KEY`，当前无法执行模型问答。")

    if "audit_messages" not in st.session_state:
        st.session_state["audit_messages"] = [
            {"role": "assistant", "content": "请输入审计相关问题，我会结合知识库回答并给出依据。"}
        ]

    if "audit_rag_service" not in st.session_state and runtime_status["dashscope_api_key"]:
        st.session_state["audit_rag_service"] = AuditRagService()

    for message in st.session_state["audit_messages"]:
        st.chat_message(message["role"]).write(message["content"])

    prompt = st.chat_input(
        "例如：存货监盘的关键控制点有哪些？",
        disabled=(not has_index) or (not runtime_status["dashscope_api_key"]),
    )

    if prompt:
        st.chat_message("user").write(prompt)
        st.session_state["audit_messages"].append({"role": "user", "content": prompt})

        with st.spinner("正在检索审计资料并生成回答..."):
            response = st.session_state["audit_rag_service"].ask(prompt, config.DEFAULT_SESSION_CONFIG)

        with st.chat_message("assistant"):
            hit_count = response.get("hit_count", len(response["citations"]))
            banner_text = (
                f"本次检索命中 <strong>{hit_count}</strong> 条高相关资料，已按审计结构输出答案并附上引用来源。"
                if hit_count > 0
                else "本次检索未命中高相关资料，因此不展示文档来源。"
            )
            st.markdown(
                f"""
<div class="audit-banner">
    {banner_text}
</div>
""",
                unsafe_allow_html=True,
            )
            render_answer_sections(response["answer"])
        cited_indexes = extract_cited_source_indexes(response["answer"])
        if response["citations"]:
            st.caption("检索候选来源")
            for index, citation in enumerate(response["citations"], start=1):
                metadata_parts = [
                    f"文档类型：{citation.doc_type}",
                    f"部门：{citation.department}",
                    f"年度：{citation.year}",
                ]
                if citation.chunk_id is not None:
                    metadata_parts.append(f"分块：{citation.chunk_id}")
                if citation.page is not None:
                    metadata_parts.append(f"页码：{citation.page}")

                cited_tag = "最终引用" if index in cited_indexes else "候选未引用"
                with st.expander(f"来源 {index} | {citation.source}", expanded=(index == 1)):
                    st.markdown(
                        f'<span class="source-tag">来源 {index}</span>'
                        f'<span class="source-tag">{citation.doc_type}</span>'
                        f'<span class="source-tag">{cited_tag}</span>',
                        unsafe_allow_html=True,
                    )
                    st.write(f"摘要：{citation.summary}")
                    st.caption(" | ".join(metadata_parts))
        else:
            st.caption("未检索到可展示的引用来源。")

        st.session_state["audit_messages"].append(
            {"role": "assistant", "content": humanize_citation_labels(response["answer"])}
        )
