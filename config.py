from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "db"

RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SAMPLE_DATA_DIR = DATA_DIR / "samples"

VECTOR_DB_DIR = DB_DIR / "chroma_db"
CHAT_HISTORY_DIR = DB_DIR / "chat_history"
FILE_INDEX_PATH = DB_DIR / "file_index.json"

COLLECTION_NAME = "audit_rag"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
MAX_SPLIT_CHAR_NUMBER = 1000
SEPARATORS = ["\n\n", "\n", "。", "！", "？", ".", "!", "?", " ", ""]
DASHSCOPE_API_KEY="sk-4bb3deca6a2a487186c844a4d9bfd57d"

RETRIEVAL_TOP_K = 4
RETRIEVAL_MAX_DISTANCE = 0.9

EMBEDDING_MODEL_NAME = "text-embedding-v3"
CHAT_MODEL_NAME = "qwen3-max"

DEFAULT_SESSION_CONFIG = {
    "configurable": {
        "session_id": "audit_user_001",
    }
}

SUPPORTED_FILE_TYPES = ["txt", "pdf", "docx"]


def ensure_directories() -> None:
    for path in (
        DATA_DIR,
        DB_DIR,
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        SAMPLE_DATA_DIR,
        VECTOR_DB_DIR,
        CHAT_HISTORY_DIR,
    ):
        path.mkdir(parents=True, exist_ok=True)
