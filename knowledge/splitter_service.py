from langchain_text_splitters import RecursiveCharacterTextSplitter

import config


class SplitterService:
    def __init__(self):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
            separators=config.SEPARATORS,
            length_function=len,
        )

    def split_text(self, text: str) -> list[str]:
        if len(text) <= config.MAX_SPLIT_CHAR_NUMBER:
            return [text]
        return self.splitter.split_text(text)
