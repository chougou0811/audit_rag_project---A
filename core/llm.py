from langchain_community.chat_models import ChatTongyi

import config


def build_chat_model():
    return ChatTongyi(model=config.CHAT_MODEL_NAME)
