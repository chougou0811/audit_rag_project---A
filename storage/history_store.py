import json
from pathlib import Path
from typing import Sequence

from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict

import config


def get_history(session_id: str):
    return FileChatMessageHistory(session_id, config.CHAT_HISTORY_DIR)


class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, session_id: str, storage_path: Path):
        self.session_id = session_id
        self.storage_path = storage_path
        self.file_path = self.storage_path / f"{self.session_id}.json"
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        all_messages = list(self.messages)
        all_messages.extend(messages)
        serialized = [message_to_dict(message) for message in all_messages]

        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(serialized, file, ensure_ascii=False)

    @property
    def messages(self) -> list[BaseMessage]:
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                return messages_from_dict(json.load(file))
        except FileNotFoundError:
            return []

    def clear(self) -> None:
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump([], file)
