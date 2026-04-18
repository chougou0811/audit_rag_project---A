import hashlib


class DedupService:
    def calculate_md5(self, content: str, encoding: str = "utf-8") -> str:
        md5_obj = hashlib.md5()
        md5_obj.update(content.encode(encoding=encoding))
        return md5_obj.hexdigest()
