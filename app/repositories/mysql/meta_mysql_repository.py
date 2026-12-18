from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.mysql.column_info_mysql import ColumnInfoMySQL
from app.models.mysql.column_metric_mysql import ColumnMetricMySQL
from app.models.mysql.metric_info_mysql import MetricInfoMySQL
from app.models.mysql.table_info_mysql import TableInfoMySQL


class MetaMysqlRepository:
    def __init__(self,session:AsyncSession):
        self.session=session

    def save_table_infos(self, table_infos:list[TableInfoMySQL]):
        """
        批量保存表信息到meta
        :param table_infos:
        :return:
        """
        self.session.add_all(table_infos)

    def save_column_infos(self, column_infos:list[ColumnInfoMySQL]):
        """
        批量保存字段信息到meta
        :param column_infos:
        :return:
        """
        self.session.add_all(column_infos)

    def save_metric_infos(self, metric_infos:list[MetricInfoMySQL]):
        """
        保存指标列表
        :param metric_infos:
        :return:
        """
        self.session.add_all(metric_infos)

    def save_column_metric_infos(self, column_metric_infos:list[ColumnMetricMySQL]):
        """
        保存字段指标信息
        :param column_metric_infos:
        :return:
        """
        self.session.add_all(column_metric_infos)

    async def get_column_info_by_id(self, column_id):
        """
        根据id查询字段对象
        :param relevant_column:
        :return:
        """
        return await self.session.get(ColumnInfoMySQL, column_id)

    async def get_column_key_by_table_id(self, table_id: str):
        """
        根据表名，查询主外键
        :param table_id:
        :return:
        """
        # 定义sql语句
        sql = """
            select *from  column_info
            where table_id=:table_id
            and role in ('primary_key','foreign_key')
            """

        # 指定返回结果和绑定sql
        query = select(ColumnInfoMySQL).from_statement(text(sql))

        # 执行sql
        result = await self.session.execute(query, {"table_id": table_id})

        return result.scalars().fetchall()

    async def get_table_info_by_id(self, table_id: str):
        return await self.session.get(TableInfoMySQL, table_id)
