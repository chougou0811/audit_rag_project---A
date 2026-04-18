import streamlit as st

from config import SUPPORTED_FILE_TYPES, ensure_directories
from knowledge.ingest_service import IngestService
from runtime_checks import get_runtime_status


def render_result_summary(result: dict) -> None:
    status_map = {
        "success": ("入库成功", "#2d6a4f", "#eef7f2"),
        "skipped": ("已跳过", "#bc6c25", "#fff4ea"),
        "error": ("处理失败", "#a4133c", "#fff0f3"),
    }
    status_label, border_color, background = status_map.get(
        result["status"], ("未知状态", "#457b9d", "#eef4f8")
    )

    st.markdown(
        f"""
<div style="background:{background};border:1px solid rgba(16,38,58,0.08);border-left:6px solid {border_color};
border-radius:20px;padding:18px 20px;margin-top:12px;margin-bottom:14px;">
    <div style="font-size:1.05rem;font-weight:700;color:#1c2a39;margin-bottom:10px;">{status_label}</div>
    <div style="color:#4b5d6b;line-height:1.8;">
        文件名：{result.get("filename", "未知文件")}<br>
        {f"分块数量：{result.get('chunk_count')}<br>" if result.get("chunk_count") is not None else ""}
        {f"内容指纹：{result.get('content_md5')}<br>" if result.get("content_md5") else ""}
        {f"保存路径：{result.get('saved_path')}<br>" if result.get("saved_path") else ""}
        {f"说明：{result.get('message')}" if result.get("message") else ""}
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    if result.get("cleaning_stats"):
        stats = result["cleaning_stats"]
        col1, col2, col3 = st.columns(3)
        col1.metric("原始字符数", stats["original_length"])
        col2.metric("清洗后字符数", stats["cleaned_length"])
        col3.metric("减少字符数", stats["removed_characters"])


def render_page() -> None:
    ensure_directories()
    runtime_status = get_runtime_status()

    st.markdown(
        """
<div style="background:linear-gradient(135deg,#f8efe4 0%,#eef4f8 100%);border:1px solid rgba(16,38,58,0.08);border-radius:24px;padding:24px 26px;margin-bottom:18px;">
    <h1 style="margin:0 0 8px 0;color:#1c2a39;">审计文档上传</h1>
    <p style="margin:0;color:#4b5d6b;line-height:1.7;">
        建议优先上传制度文件、审计准则和案例材料。演示测试时也可以上传其他文本型文件。
    </p>
</div>
""",
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns([2, 1])
    with left_col:
        st.info("演示建议先上传 `txt` 文件；如需上传 PDF 或 DOCX，请先确认依赖已安装。")
    with right_col:
        st.markdown(
            """
<div style="background:#fbf8f2;border:1px solid rgba(16,38,58,0.08);border-radius:18px;padding:14px 16px;">
    <strong>清洗动作</strong><br>
    空白归一、页码过滤、控制字符清理、空行合并
</div>
""",
            unsafe_allow_html=True,
        )

    if not runtime_status["pypdf"]:
        st.warning("当前未安装 `pypdf`，上传 PDF 会失败。")
    if not runtime_status["python_docx"]:
        st.warning("当前未安装 `python-docx`，上传 DOCX 会失败。")

    st.markdown(
        """
<div style="background:#fffdf9;border:1px solid rgba(16,38,58,0.08);border-radius:22px;padding:20px 22px;margin-top:10px;margin-bottom:16px;">
""",
        unsafe_allow_html=True,
    )
    doc_type = st.selectbox("文档类型", ["制度文件", "审计准则", "案例材料", "工作底稿", "其他"])
    form_col1, form_col2 = st.columns(2)
    with form_col1:
        department = st.text_input("所属部门", value="审计部")
    with form_col2:
        year = st.text_input("年度", value="2026")

    uploaded_file = st.file_uploader("请选择文件", type=SUPPORTED_FILE_TYPES, accept_multiple_files=False)
    st.markdown("</div>", unsafe_allow_html=True)

    if "ingest_service" not in st.session_state:
        st.session_state["ingest_service"] = IngestService()

    if uploaded_file is not None:
        metadata = {
            "doc_type": doc_type,
            "department": department,
            "year": year,
            "operator": "admin",
        }
        with st.spinner("正在解析并写入知识库..."):
            result = st.session_state["ingest_service"].ingest_uploaded_file(uploaded_file, metadata)
        if result["status"] == "success":
            st.success("文档已成功入库。")
        elif result["status"] == "skipped":
            st.warning(result["message"])
        else:
            st.error(result["message"])
        render_result_summary(result)
        with st.expander("查看原始结果详情"):
            st.json(result)
