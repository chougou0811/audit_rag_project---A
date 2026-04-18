from pathlib import Path
import sys

import streamlit as st

import os
# 替换为你自己在阿里云百炼平台申请的 DashScope API Key
os.environ["DASHSCOPE_API_KEY"] = "sk-4bb3deca6a2a487186c844a4d9bfd57d"

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import config
from runtime_checks import get_runtime_status, get_status_messages


config.ensure_directories()
st.set_page_config(page_title="Audit RAG Project", layout="wide")

PAGES = {
    "首页": "home",
    "上传文档": "upload",
    "智能问答": "qa",
    "知识库管理": "admin",
}


def render_global_styles() -> None:
    st.markdown(
        """
<style>
[data-testid="stSidebar"] {
    background:
        radial-gradient(circle at top left, rgba(216, 162, 94, 0.16), transparent 28%),
        linear-gradient(180deg, #10263a 0%, #17344d 100%);
}
[data-testid="stSidebar"] * {
    color: #f3efe6;
}
[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(255, 255, 255, 0.08);
    color: #f6f1e8;
    font-weight: 700;
    text-align: left;
    padding: 0.72rem 0.95rem;
    box-shadow: none;
}
[data-testid="stSidebar"] .stButton > button:hover {
    border-color: rgba(216, 162, 94, 0.5);
    background: rgba(255, 255, 255, 0.14);
    color: #ffffff;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #ff6b6b 0%, #ff8e53 100%);
    border-color: rgba(255, 255, 255, 0.18);
    color: #ffffff;
}
[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: rgba(255, 255, 255, 0.08);
    color: #f6f1e8;
}
.sidebar-panel {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    padding: 16px 16px 14px 16px;
    margin-bottom: 14px;
}
.sidebar-title {
    font-size: 1.1rem;
    font-weight: 700;
    margin-bottom: 4px;
}
.sidebar-subtitle {
    font-size: 0.86rem;
    color: #d8d2c8;
    line-height: 1.55;
}
.home-hero {
    background:
        linear-gradient(135deg, #f5efe6 0%, #f0e4d4 40%, #e6edf4 100%);
    border-radius: 24px;
    padding: 28px 30px;
    border: 1px solid rgba(16, 38, 58, 0.08);
    margin-bottom: 20px;
}
.home-hero h1 {
    margin: 0 0 10px 0;
    color: #1c2a39;
    font-size: 2.5rem;
}
.home-hero p {
    margin: 0;
    color: #405162;
    font-size: 1.02rem;
    line-height: 1.7;
}
.status-card {
    border-radius: 18px;
    padding: 18px;
    background: #fbf8f2;
    border: 1px solid rgba(16, 38, 58, 0.08);
}
.page-shell {
    background: linear-gradient(180deg, #fcfaf6 0%, #f5f1e8 100%);
    border: 1px solid rgba(16, 38, 58, 0.08);
    border-radius: 24px;
    padding: 24px 26px;
    margin-bottom: 18px;
}
</style>
""",
        unsafe_allow_html=True,
    )


def render_sidebar() -> None:
    runtime_status = get_runtime_status()
    with st.sidebar:
        st.markdown(
            """
<div class="sidebar-panel">
    <div class="sidebar-title">审计大模型系统</div>
    <div class="sidebar-subtitle">
        文档入库、知识问答与知识库管理统一入口。
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

        st.markdown('<div class="sidebar-panel">', unsafe_allow_html=True)
        for label, page_id in PAGES.items():
            button_type = "primary" if st.session_state["current_page"] == page_id else "secondary"
            if st.button(label, key=f"nav_{page_id}", use_container_width=True, type=button_type):
                st.session_state["current_page"] = page_id
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            f"""
<div class="sidebar-panel">
    <div class="sidebar-title">运行状态</div>
    <div class="sidebar-subtitle">
        API Key：{"已配置" if runtime_status["dashscope_api_key"] else "未配置"}<br>
        PDF：{"可用" if runtime_status["pypdf"] else "不可用"}<br>
        DOCX：{"可用" if runtime_status["python_docx"] else "不可用"}
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

        st.caption("建议先上传文档，再进入问答页面。")
        return st.session_state["current_page"]


def render_home() -> None:
    runtime_status = get_runtime_status()

    st.markdown(
        """
<div class="home-hero">
    <h1>审计大模型智能问答</h1>
    <p>
        面向制度、准则、案例与业务材料的文档问答原型系统。
        当前版本聚焦文档入库、知识检索、结构化回答与引用追踪。
    </p>
</div>
""",
        unsafe_allow_html=True,
    )

    for message in get_status_messages():
        st.warning(message)

    st.subheader("当前 V1 能力")
    st.markdown(
        """
- 上传 `txt`、`pdf`、`docx` 文档并入库
- 为文档生成分块和元数据
- 基于知识库进行审计问答
- 返回结构化审计回答
- 返回带摘要和元数据的引用来源
- 保存会话历史和文件索引
"""
    )

    st.subheader("运行状态")
    col1, col2, col3 = st.columns(3)
    col1.metric("DashScope API Key", "已配置" if runtime_status["dashscope_api_key"] else "未配置")
    col2.metric("PDF 解析", "可用" if runtime_status["pypdf"] else "不可用")
    col3.metric("DOCX 解析", "可用" if runtime_status["python_docx"] else "不可用")

    st.markdown(
        '<div class="status-card">当前主页已简化，页面切换请使用左侧导航面板。'
        '建议上传与目标问题强相关的文档，避免知识库混入太多无关材料。</div>',
        unsafe_allow_html=True,
    )

    st.caption(f"向量库目录: {config.VECTOR_DB_DIR}")


if "current_page" not in st.session_state:
    st.session_state["current_page"] = "home"

render_global_styles()
render_sidebar()

if st.session_state["current_page"] == "home":
    render_home()
elif st.session_state["current_page"] == "upload":
    import app_upload

    app_upload.render_page()
elif st.session_state["current_page"] == "qa":
    import app_qa

    app_qa.render_page()
else:
    import app_admin

    app_admin.render_page()
