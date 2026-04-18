from enum import Enum


class AuditDocumentType(str, Enum):
    POLICY = "制度文件"
    STANDARD = "审计准则"
    CASE = "案例材料"
    WORKPAPER = "工作底稿"
    OTHER = "其他"
