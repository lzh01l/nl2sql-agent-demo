from qdrant_client import AsyncQdrantClient, models
from qdrant_client.grpc import PointStruct

from app.config.app_config import app_config
from app.models.qdrant.metric_info_qdrant import MetricInfoQdrant


class MetricQdrantRepository:
    collection_name="data-lx-agent-metrics"
    def __init__(self,client:AsyncQdrantClient):
        self.client=client

    async def ensure_collection(self):
        """
        确保指标集合存在
        :return:
        """
        if not await self.client.collection_exists(collection_name=self.collection_name):
            # 不存在 创建结合
            await self.client.create_collection(
                collection_name=self.collection_name,
                # size 向量维度  distance 相似度
                vectors_config=models.VectorParams(size=app_config.qdrant.embedding_size,
                                                   distance=models.Distance.COSINE),
            )

    async def upsert_metric(self, ids, payloads:list[MetricInfoQdrant], embeddings:list[list[float]]):
        # 组合存储结构
        zipped=list(zip(ids,payloads,embeddings))
        # 转换结构
        points = [models.PointStruct(
            id=id,
            payload=paylod,
            vector=embedding,
        ) for id, paylod, embedding in zipped]

        # points=[PointStruct(
        #     id=id,
        #     vector=embedding,
        #     payload=payload)
        #     for id,payload,embedding in zipped]

        await self.client.upsert(
            collection_name=self.collection_name,
            wait=True,
            points=points
        )

    async def search(self, embedding:list[float]):
        """
        召回指标列表
        :param embedding:
        :return:
        """
        response = await self.client.query_points(
            collection_name=self.collection_name,
            query=embedding,
            score_threshold=0.7
        )

        return [point.payload for point in response.points]
