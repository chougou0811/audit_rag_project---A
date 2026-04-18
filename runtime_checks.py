import importlib.util
import os


def is_module_available(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def get_runtime_status() -> dict:
    has_api_key = bool(os.getenv("DASHSCOPE_API_KEY"))
    return {
        "dashscope_api_key": has_api_key,
        "pypdf": is_module_available("pypdf"),
        "python_docx": is_module_available("docx"),
    }


def get_status_messages() -> list[str]:
    status = get_runtime_status()
    messages = []

    if not status["dashscope_api_key"]:
        messages.append("未检测到环境变量 `DASHSCOPE_API_KEY`，问答和向量化将无法调用模型。")
    if not status["pypdf"]:
        messages.append("未安装 `pypdf`，当前无法解析 PDF 文件。")
    if not status["python_docx"]:
        messages.append("未安装 `python-docx`，当前无法解析 DOCX 文件。")

    return messages
