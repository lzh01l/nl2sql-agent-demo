import os
from langchain.chat_models import init_chat_model

from app.config.app_config import app_config

model=init_chat_model(
    model=app_config.llm.model_name,
    api_key=app_config.llm.api_key,
    temperature=0
)

if __name__ == '__main__':
    for chunk in model.stream("你是谁"):
        print(chunk.content,end="")
