import asyncio
from typing import Optional

from elasticsearch import AsyncElasticsearch

from app.config.app_config import app_config, ESConfig


class EsClientManager:
    def __init__(self, config: ESConfig):
        self.client: Optional[AsyncElasticsearch] = None
        self.config = config

    def _get_url(self):
        return f"http://{self.config.host}:{self.config.port}"

    def init(self):
        self.client = AsyncElasticsearch(
            hosts=[self._get_url()]
        )

    async def close(self):
        await  self.client.close()


es_client_manager = EsClientManager(app_config.es)

if __name__ == '__main__':
    # 初始化ESClient对象
    es_client_manager.init()
    # 获取客户端对象
    client = es_client_manager.client


    async def test():
        # 查询指定所以你是否存在 my_index
        if not await client.indices.exists(index="my_index_py"):
            await client.indices.create(
                index="my_index_py",
                mappings={
                    "dynamic": False,
                    "properties": {
                        "name": {
                            "type": "text"
                        },
                        "author": {
                            "type": "text"
                        },
                        "release_date": {
                            "type": "date",
                            "format": "yyyy-MM-dd"
                        },
                        "page_count": {
                            "type": "integer"
                        }
                    }
                },
            )
        # # 添加文档
        # await client.bulk(
        #     operations=[
        #         {
        #             "index": {
        #                 "_index": "my_index_py"
        #             }
        #         },
        #         {
        #             "name": "Revelation Space",
        #             "author": "Alastair Reynolds",
        #             "release_date": "2000-03-15",
        #             "page_count": 585
        #         },
        #         {
        #             "index": {
        #                 "_index": "my_index_py"
        #             }
        #         },
        #         {
        #             "name": "1984",
        #             "author": "George Orwell",
        #             "release_date": "1985-06-01",
        #             "page_count": 328
        #         },
        #         {
        #             "index": {
        #                 "_index": "my_index_py"
        #             }
        #         },
        #         {
        #             "name": "Fahrenheit 451",
        #             "author": "Ray Bradbury",
        #             "release_date": "1953-10-15",
        #             "page_count": 227
        #         },
        #         {
        #             "index": {
        #                 "_index": "my_index_py"
        #             }
        #         },
        #         {
        #             "name": "Brave New World",
        #             "author": "Aldous Huxley",
        #             "release_date": "1932-06-01",
        #             "page_count": 268
        #         },
        #         {
        #             "index": {
        #                 "_index": "my_index_py"
        #             }
        #         },
        #         {
        #             "name": "The Handmaids Tale",
        #             "author": "Margaret Atwood",
        #             "release_date": "1985-06-01",
        #             "page_count": 311
        #         }
        #     ],
        # )


        # 查询
        resp = await client.search(
            index="my_index_py",
            query={
                "match": {
                    "name": "Handmaids"
                }
            },
        )
        # print(resp)
        print(resp["hits"]["hits"][0]["_source"])

        await es_client_manager.close()
    asyncio.run(test())
