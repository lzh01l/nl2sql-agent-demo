import asyncio
from typing import Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession, async_sessionmaker

from app.config.app_config import app_config, DBConfig


class MysqlClientManager:
    def __init__(self,config:DBConfig):
        self.engine:Optional[AsyncEngine]=None
        self.config=config
        self.session_factory=None

    def _get_url(self):
        """
        编辑连接数据路径
        :return:
        """

        return f"mysql+asyncmy://{self.config.user}:{self.config.password}@{self.config.host}:{self.config.port}/{self.config.database}?charset=utf8mb4"

    def init(self):
        """
        初始化连接引擎
        :return:
        """
        self.engine = create_async_engine(
            self._get_url(),
            pool_size=10,
            pool_pre_ping=True

        )

        # 创建session工厂
        self.session_factory= async_sessionmaker(
            bind=self.engine,
            autoflush=True,
            autobegin=True,
            expire_on_commit=False

        )



    async def close(self):
        """
        释放资源
        :return:
        """
        await self.engine.dispose()

meta_mysql_client_manager = MysqlClientManager(app_config.db_meta)

dw_mysql_client_manager = MysqlClientManager(app_config.db_dw)



# 需求：查询dw库中的fact_order表，获取10条记录
# select *From fact_order limit 10


if __name__ == '__main__':
    # 初始化客户端实例对象
    dw_mysql_client_manager.init()
    async def test():
        # 获取session
        # async with AsyncSession(bind=dw_mysql_client_manager.engine,autoflush=True,autobegin=True,expire_on_commit=False) as session:
        async with dw_mysql_client_manager.session_factory() as session:
            # 编写sql语句
            sql = "select *From fact_order limit 10"
            # 发送session
            result =await session.execute(text(sql))

            # [Row]
            # ('ORD20250101001', 'C001', 'P001', 20250101, 'R001', 2, 1598.0)
            # print(type(result.fetchall()[0]))
            print(result.fetchall()[0].order_id)
            # 获取结果
            # rows =result.fetchall()
            # rows =result.mappings().fetchall()
            # <class 'list'>
            # print(type(rows))
            # # [(),(),(),()]-->[{},{},{}]
            # print(rows)



        print("异步函数执行..")
        # 释放资源
        await dw_mysql_client_manager.close()

    asyncio.run(test())
