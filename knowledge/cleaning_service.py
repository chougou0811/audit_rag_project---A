import re


class CleaningService:
    def clean_text(self, text: str) -> dict:
        original_length = len(text)

        cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
        cleaned = self._normalize_unicode_spaces(cleaned)
        cleaned = self._remove_control_characters(cleaned)
        cleaned = self._remove_page_noise(cleaned)
        cleaned = self._normalize_punctuation(cleaned)
        cleaned = self._collapse_blank_lines(cleaned)
        cleaned = self._strip_line_edges(cleaned)
        cleaned = cleaned.strip()

        return {
            "cleaned_text": cleaned,
            "stats": {
                "original_length": original_length,
                "cleaned_length": len(cleaned),
                "removed_characters": max(original_length - len(cleaned), 0),
            },
        }

    def _normalize_unicode_spaces(self, text: str) -> str:
        text = text.replace("\u3000", " ")
        text = text.replace("\xa0", " ")
        return re.sub(r"[ \t]+", " ", text)

    def _remove_control_characters(self, text: str) -> str:
        return re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text)

    def _remove_page_noise(self, text: str) -> str:
        cleaned_lines = []
        for line in text.split("\n"):
            stripped = line.strip()
            if not stripped:
                cleaned_lines.append("")
                continue

            if re.fullmatch(r"第?\s*\d+\s*页", stripped):
                continue
            if re.fullmatch(r"-?\s*\d+\s*-?", stripped):
                continue
            if re.fullmatch(r"page\s*\d+", stripped, flags=re.IGNORECASE):
                continue

            cleaned_lines.append(line)
        return "\n".join(cleaned_lines)

    def _normalize_punctuation(self, text: str) -> str:
        replacements = {
            "，": "，",
            "。": "。",
            "；": "；",
            "：": "：",
            "（": "（",
            "）": "）",
        }
        for old, new in replacements.items():
            text = text.replace(old, new)

        text = re.sub(r"[ ]*([，。；：！？])", r"\1", text)
        text = re.sub(r"([（])\s+", r"\1", text)
        text = re.sub(r"\s+([）])", r"\1", text)
        return text

    def _collapse_blank_lines(self, text: str) -> str:
        return re.sub(r"\n{3,}", "\n\n", text)

    def _strip_line_edges(self, text: str) -> str:
        return "\n".join(line.strip() for line in text.split("\n"))
