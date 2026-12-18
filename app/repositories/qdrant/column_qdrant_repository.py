from qdrant_client import AsyncQdrantClient, models

from app.config.app_config import app_config


class ColumnQdrantRepository:
    collection_name="data-lx-agent-column"

    def __init__(self,client:AsyncQdrantClient):
        self.client=client

    async def ensure_collection(self):
        """
        确保集合存在
        :return:
        """
        if not await  self.client.collection_exists(collection_name=self.collection_name):
            # 不存在 创建结合
            await self.client.create_collection(
                collection_name=self.collection_name,
                # size 向量维度  distance 相似度
                vectors_config=models.VectorParams(size=app_config.qdrant.embedding_size, distance=models.Distance.COSINE),
            )

    async def upsert_column(self, ids, payloads, embeddings,batch_size=20):
        """
        保存字段向量
        :param ids:
        :param payloads:
        :param embeddings:
        :return:
        """
        # 组合数据
        zipped=list(zip(ids,payloads,embeddings))
        # 实现批量保存
        for i in range(0,len(zipped),batch_size):
            # 获取批量保存的数据  [(), ()]
            batch_zipped=zipped[i:i+batch_size]
            # 组装批次存储结构
            points=[models.PointStruct(
                        id=id,
                        payload=paylod,
                        vector=embedding,
                    )   for id,paylod,embedding  in batch_zipped]

            #  保存实现
            await self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
    async def search(self, embedding:list[float]):
       """
       匹配查询字段
       :param embedding:
       :return:
       """
       response = await self.client.query_points(
           collection_name=self.collection_name,
           query=embedding,
           score_threshold=0.7
       )

       return [point.payload for point in response.points]
