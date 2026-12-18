from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class DwMysqlRepository:
    def __init__(self,session:AsyncSession):
        self.session = session

    async def get_column_types(self, name:str):
        """
        根据表查询字段的类型，返回的字典类型
        :param name:
        :return:
        """
        # 定义sql
        sql =f"show columns from  {name} "
        # 执行sql
        result =await self.session.execute(text(sql))
        # 获取结果
        return {row.Field: row.Type  for row in result.fetchall()}

    async def get_column_values(self, table_name, column_name,limit:int =10 ):

        """
        根据字段查询实例值
        :param table_name:
        :param column_name:
        :return:
        """
        # 构建sql
        sql =f"select distinct({column_name})  from {table_name}  limit {limit}"
        # 执行
        result = await self.session.execute(text(sql))
        # 获取结果[row(),row()]
        return result.scalars().fetchall()
    async def get_db_info(self):
        """
        获取数据库信息
        :return:
        """
        # 查询数据库版本
        result=await self.session.execute(text("select version()"))
        # 解析获取版本
        version =result.scalar()

        # 获取方言
        dialect=self.session.get_bind().dialect.name

        return {"version":version,"dialect":dialect}

    async def validate_sql(self, sql: str):
        """
        校验sql
        :param sql:
        :return:
        """

        await self.session.execute(text(f"explain {sql}"))

    async def execute_sql(self, sql: str):
        """
        校验sql
        :param sql:
        :return:
        """

        result = await self.session.execute(text(sql))

        return [dict(row) for row in result.mappings().fetchall()]
