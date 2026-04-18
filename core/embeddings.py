from langchain_community.embeddings import DashScopeEmbeddings

import config


def build_embedding_model():
    return DashScopeEmbeddings(model=config.EMBEDDING_MODEL_NAME)
