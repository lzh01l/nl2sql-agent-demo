import asyncio
from typing import Optional

from langchain_huggingface import HuggingFaceEndpointEmbeddings

from app.config.app_config import app_config, EmbeddingConfig


class EmbeddingClientManager:
    def __init__(self,config:EmbeddingConfig):
        self.embeddings:Optional[HuggingFaceEndpointEmbeddings]=None
        self.config=config

    def _get_url(self):

        return f"http://{self.config.host}:{self.config.port}"

    def init(self):
        self.embeddings = HuggingFaceEndpointEmbeddings(model=self._get_url())


embedding_client_manager= EmbeddingClientManager(app_config.embedding)

if __name__ == '__main__':
    embedding_client_manager.init()
    embeddings= embedding_client_manager.embeddings
    async def test():
        text = "我爱中国,我爱江山，你爱美女"
        # list[flout]
        # query_result = await embeddings.aembed_query(text)
        # list[list[float],list[float]]
        query_result = await embeddings.aembed_documents([text])
        print(query_result)
        print(len(query_result))

    asyncio.run(test())
