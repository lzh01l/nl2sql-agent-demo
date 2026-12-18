import asyncio

from typing import Optional

from numpy import random
from qdrant_client import AsyncQdrantClient, models

from app.config.app_config import app_config, QdrantConfig


class QdrantClientManager:
    def __init__(self,config:QdrantConfig):
        self.config=config
        self.client:Optional[AsyncQdrantClient]=None


    def _get_url(self):
        return f"http://{self.config.host}:{self.config.port}"



    def init(self):
        self.client = AsyncQdrantClient(url=self._get_url())

    async def close(self):
       await  self.client.close()

qdrant_client_manager= QdrantClientManager(app_config.qdrant)


if __name__ == '__main__':

    # 初始化客户端对象
    qdrant_client_manager.init()
    # 获取客户端
    client =qdrant_client_manager.client

    async def test():

        # 判断集合是否存在
        if not await client.collection_exists(collection_name="my_collection"):
            # 创建集合
            await client.create_collection(
                collection_name="my_collection",
                vectors_config=models.VectorParams(size=app_config.qdrant.embedding_size, distance=models.Distance.COSINE),
            )
        # # 存储数据
        # await client.upsert(
        #     collection_name="my_collection",
        #     points=[
        #         models.PointStruct(
        #             id=i,
        #             payload={
        #                 "color": "red",
        #             },
        #             vector=[ random.random() for _ in range(1024)],
        #         ) for i in range(100)
        #     ],
        # )
        # 查询数据
        response = await client.query_points(
            collection_name="my_collection",
            query=[ random.random() for _ in range(1024)],
            score_threshold=0.78
        )
        print(response)
        # print(response.points[0].payload)
        for point in response.points:
            print(point)

        # points = [ScoredPoint(id=5, version=2, score=0.7655252, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=57, version=2, score=0.7654989, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=19, version=2, score=0.7641616, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=53, version=2, score=0.76253164, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=63, version=2, score=0.7625056, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=7, version=2, score=0.7620435, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=54, version=2, score=0.76199013, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=75, version=2, score=0.76004624, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=67, version=2, score=0.7594304, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None),
        #           ScoredPoint(id=71, version=2, score=0.75931984, payload={'color': 'red'}, vector=None, shard_key=None,
        #                       order_value=None)]

        # 释放资源
        await client.close()




    asyncio.run(test())
