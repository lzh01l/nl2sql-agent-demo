from elasticsearch import AsyncElasticsearch

from app.models.es.value_info_es import ValueInfoEs


class ValueEsRepository:

    es_index_name="data-lx-agent-values"
    es_index_mappings = {
        "dynamic": False,
        "properties": {
            "id": {"type": "keyword"},
            "value": {"type": "text", "analyzer": "ik_max_word", "search_analyzer": "ik_max_word"},

            "type": {"type": "keyword"},
            "column_id": {"type": "keyword"},
            "column_name": {"type": "keyword"},
            "table_id": {"type": "keyword"},
            "table_name": {"type": "keyword"},
        }
    }

    def __init__(self,client:AsyncElasticsearch):
        self.client=client

    async def ensure_index(self):
        """
        确保字段取值索引存在
        :return:
        """
        # 判断指定的索引是否存在
        if not await self.client.indices.exists(index=self.es_index_name):
            # 不存在，创建索引
            await self.client.indices.create(
                index=self.es_index_name,
                mappings=self.es_index_mappings
            )

    async def upsert_values(self, value_infos:list[ValueInfoEs],batch_size=30):
        """
        保存取值列表
        :param value_infos:
        :return:
        """

        # 遍历总列表，取批次数据
        for i in range(0,len(value_infos),batch_size):
            # 获取批次数据
            batch_value_infos = value_infos[i:i+batch_size]

            # 处理保存结构
            operations=[]
            # 遍历处理
            for batch_value_info in batch_value_infos:
                # 声明索引结构
                operations.append({
                        "index": {
                            "_index": self.es_index_name
                        }
                    })
                # 添加实际数据
                operations.append(batch_value_info)
            # 保存批次数据
            await self.client.bulk(
                operations=operations
            )

    async def search(self, keyword: str):
        """
        关键字匹配
        :param keyword:
        :return:
        """
        resp = await self.client.search(
            index=self.es_index_name,
            query={
                "match": {
                    "value": keyword
                }
            },
        )

        return [hit["_source"] for hit in resp["hits"]["hits"]]
