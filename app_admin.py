import streamlit as st
import json

from config import FILE_INDEX_PATH, ensure_directories
from core.embeddings import build_embedding_model
from runtime_checks import get_runtime_status
from storage.vector_store import VectorStoreService


def render_page() -> None:
    ensure_directories()
    st.markdown(
        """
<div style="background:linear-gradient(135deg,#eef4f8 0%,#f8efe4 100%);border:1px solid rgba(16,38,58,0.08);border-radius:24px;padding:24px 26px;margin-bottom:18px;">
    <h1 style="margin:0 0 8px 0;color:#1c2a39;">知识库管理</h1>
    <p style="margin:0;color:#4b5d6b;line-height:1.7;">
        查看文件索引、分块统计和当前知识库状态，用于演示入库成果。
    </p>
</div>
""",
        unsafe_allow_html=True,
    )
    runtime_status = get_runtime_status()

    st.caption(f"文件索引位置: {FILE_INDEX_PATH}")

    if FILE_INDEX_PATH.exists():
        with open(FILE_INDEX_PATH, "r", encoding="utf-8") as file:
            try:
                records = json.load(file)
            except json.JSONDecodeError:
                records = []
    else:
        records = []

    metric_col1, metric_col2 = st.columns(2)
    metric_col1.metric("已登记文件数", len(records))
    if runtime_status["dashscope_api_key"]:
        try:
            vector_store_service = VectorStoreService(build_embedding_model())
            metric_col2.metric("向量分块数", vector_store_service.count())
        except Exception as exc:
            st.warning(f"无法读取向量库统计信息：{exc}")

    if records:
        st.markdown(
            """
<div style="background:#fffdf9;border:1px solid rgba(16,38,58,0.08);border-radius:22px;padding:14px 16px;margin-top:12px;">
""",
            unsafe_allow_html=True,
        )
        st.dataframe(records, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("当前还没有入库记录，请先上传文档。")
