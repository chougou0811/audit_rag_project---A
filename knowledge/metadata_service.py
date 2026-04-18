from datetime import datetime


class MetadataService:
    def build_metadata(self, filename: str, extra_metadata: dict, chunk_index: int) -> dict:
        """
        构建并清洗存入向量数据库的元数据 (Metadata)
        """
        if extra_metadata is None:
            extra_metadata = {}

        # 1. 必填基础字段：强转类型，确保绝对不为 None
        metadata = {
            "source": str(filename),
            "upload_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "doc_type": str(extra_metadata.get("doc_type") or "未分类"),
            "department": str(extra_metadata.get("department") or "全部"),
            "year": str(extra_metadata.get("year") or "全部"),
            "operator": str(extra_metadata.get("operator") or "system"),
            "chunk_id": int(chunk_index),
        }

        # 2. 扩展字段与人工标注（单选）：有值才存入
        string_fields = [
            "topic", "region", "policy_level",
            "legal_hierarchy", "geographic_scope", "validity_status"
        ]
        for field in string_fields:
            val = extra_metadata.get(field)
            if val:
                metadata[field] = str(val)

        # 3. 特殊处理（多选转字符串）：ChromaDB 不支持列表结构
        # 例如将 ["财务审计", "工程审计"] 转换为 "财务审计,工程审计"
        list_fields = ["business_domain", "audit_scenario"]
        for field in list_fields:
            val = extra_metadata.get(field)
            if val:
                if isinstance(val, list):
                    metadata[field] = ",".join(str(v) for v in val)
                else:
                    metadata[field] = str(val)

        # 4. 特殊处理（布尔值与数值）
        if extra_metadata.get("penalty_flag") is not None:
            metadata["penalty_flag"] = bool(extra_metadata["penalty_flag"])

        if extra_metadata.get("page") is not None:
            metadata["page"] = int(extra_metadata["page"])

        return metadata