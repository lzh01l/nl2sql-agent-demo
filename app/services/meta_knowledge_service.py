import uuid
from pathlib import Path

from langchain_huggingface import HuggingFaceEndpointEmbeddings
from omegaconf import OmegaConf

from app.config.meta_config import MetaConfig
from app.core.log import logger
from app.models.es.value_info_es import ValueInfoEs
from app.models.mysql.column_info_mysql import ColumnInfoMySQL
from app.models.mysql.column_metric_mysql import ColumnMetricMySQL
from app.models.mysql.metric_info_mysql import MetricInfoMySQL
from app.models.mysql.table_info_mysql import TableInfoMySQL
from app.models.qdrant.column_info_qdrant import ColumnInfoQdrant
from app.models.qdrant.metric_info_qdrant import MetricInfoQdrant
from app.repositories.es.value_es_repository import ValueEsRepository
from app.repositories.mysql.dw_mysql_repository import DwMysqlRepository
from app.repositories.mysql.meta_mysql_repository import MetaMysqlRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository


class MetaKnowledgeService:
    def __init__(self,
                 meta_mysql_repository:MetaMysqlRepository,
                 dw_mysql_repository:DwMysqlRepository,
                 column_qdrant_repository:ColumnQdrantRepository,
                 embeddings:HuggingFaceEndpointEmbeddings,
                 value_es_repository:ValueEsRepository,
                 metric_qdrant_repository:MetricQdrantRepository):
        self.meta_mysql_repository =meta_mysql_repository
        self.dw_mysql_repository =dw_mysql_repository
        self.column_qdrant_repository=column_qdrant_repository
        self.embeddings=embeddings
        self.value_es_repository=value_es_repository
        self.metric_qdrant_repository=metric_qdrant_repository


    async def build(self,config:Path):
        # 完成配置加载
        # 加载配置文件
        content=OmegaConf.load(config)
        # 声明封装结构
        schema=OmegaConf.structured(MetaConfig)
        # 合并转换对象
        meta_config:MetaConfig = OmegaConf.to_object(OmegaConf.merge(schema,content))
        # print(meta_config)
        logger.info("完成配置信息加载")
        # 完成表处理
        if meta_config.tables:
            # 保存表信息到meta数据库
            column_infos:list[ColumnInfoMySQL]=await self._save_table_info_to_meta_db(meta_config)
            logger.info("保存表信息到meta数据库")

            # 为字段信息构建向量索引
            await self._save_column_info_to_qdrant(column_infos)
            logger.info("为字段构建向量索引")

            # 为字段取值构建全文索引
            await self._save_value_info_to_es(meta_config,column_infos)
            logger.info("为取值构建全文索引")

        # 完成指标处理
        if  meta_config.metrics:

            # 保存指标信息到meta数据库
            metric_infos:list[MetricInfoMySQL]=await self._save_metric_info_to_meta_db(meta_config)
            logger.info("保存指标信息到meta数据库")

            # 为指标信息构建向量索引
            await self._save_metric_info_to_qdrant(metric_infos)
            logger.info("为指标信息构建向量索引")


    async def _save_table_info_to_meta_db(self, meta_config):
        # 创建表封装列表
        table_infos: list[TableInfoMySQL] = []
        # 创建字段封装列表
        column_infos: list[ColumnInfoMySQL] = []

        for table in meta_config.tables:
            # 查询当前表的所有字段类型
            column_types: dict[str, str] = await self.dw_mysql_repository.get_column_types(table.name)

            # 创建表对象
            table_info = TableInfoMySQL(
                id=table.name,
                name=table.name,
                role=table.role,
                description=table.description
            )
            # 收集封装的表对象
            table_infos.append(table_info)

            # 封装字段信息
            for column in table.columns:

                # 根据指定字段查询实例值
                column_values:list[str] = await self.dw_mysql_repository.get_column_values(table.name,column.name)

                column_info = ColumnInfoMySQL(
                    id=f"{table.name}.{column.name}",
                    name=column.name,
                    type=column_types[column.name],
                    role=column.role,
                    examples=column_values,
                    description=column.description,
                    alias=column.alias,
                    table_id=table.name

                )
                column_infos.append(column_info)

        # 保存到meta数据库
        async with self.meta_mysql_repository.session.begin():
            self.meta_mysql_repository.save_table_infos(table_infos)
            self.meta_mysql_repository.save_column_infos(column_infos)

        return column_infos

    def _convert_column_info_from_mysql_to_qdrant(self, column_info:ColumnInfoMySQL):
        return ColumnInfoQdrant(
            id=column_info.id,
            name=column_info.name,
            type=column_info.type,
            role=column_info.role,
            examples=column_info.examples,
            description=column_info.description,
            alias=column_info.alias,
            table_id=column_info.table_id
        )

    async def _save_column_info_to_qdrant(self, column_infos:list[ColumnInfoMySQL]):
        # 确保字段向量集合存在
        await self.column_qdrant_repository.ensure_collection()
        # 定义结构，保存组装数据
        points: list[dict] = []
        # 构建字段向量存储数据
        for column_info in column_infos:
            # name
            points.append({
                "id": uuid.uuid4(),
                "payload": self._convert_column_info_from_mysql_to_qdrant(column_info),
                "embedding_text": column_info.name
            })

            # description
            points.append({
                "id": uuid.uuid4(),
                "payload": self._convert_column_info_from_mysql_to_qdrant(column_info),
                "embedding_text": column_info.description
            })

            # alia
            for alia in column_info.alias:
                points.append({
                    "id": uuid.uuid4(),
                    "payload": self._convert_column_info_from_mysql_to_qdrant(column_info),
                    "embedding_text": alia
                })

        # 获取所有向量文本 ["","","",""]
        embedding_texts = [point["embedding_text"] for point in points]
        # 定义向量列表 list[list[],list[],list[]]
        embeddings = []
        # 定义批次
        batch_size = 20
        # 转换为向量
        for i in range(0, len(embedding_texts), batch_size):
            # 获取批次数据
            batch_embedding_texts = embedding_texts[i:i + batch_size]
            # 转换 list[list[float],list[float]]
            batch_embeddings = await self.embeddings.aembed_documents(batch_embedding_texts)
            # 收集批次向量
            embeddings.extend(batch_embeddings)

        # 获取ids
        ids = [point["id"] for point in points]

        # 获取payload
        payloads = [point["payload"] for point in points]

        # 保存字段向量
        await self.column_qdrant_repository.upsert_column(ids, payloads, embeddings)

    async def _save_value_info_to_es(self, meta_config, column_infos):
        # 确保存储取值的索引存在
        await self.value_es_repository.ensure_index()
        # 构建数据，存储取值
        # 定义字典，存储所有字段的同步标识
        sync2column: dict = {}

        # 获取所有字段的索引情况
        for table in meta_config.tables:
            # 获取表中的字段
            for column in table.columns:
                sync2column[column.name] = column.sync

        # 封装构建的取值对象
        value_infos: list[ValueInfoEs] = []
        # 获取所有字段
        for column in column_infos:
            # 获取字段的名称
            column_name = column.name
            # 获取取标识
            sync = sync2column[column_name]
            # 判断是否需要同步索引
            if sync:
                # 根据字段查询所有取值
                column_values: list = await self.dw_mysql_repository.get_column_values(column.table_id, column_name,
                                                                                       1000)
                # 遍历组件每一个取值
                for column_value in column_values:
                    # 构建实体
                    value_info_es = ValueInfoEs(
                        id=f"{column.table_id}.{column_name}.{column_value}",
                        value=column_value,
                        type=column.type,
                        column_id=column.id,
                        column_name=column_name,
                        table_id=column.table_id,
                        table_name=column.table_id
                    )
                    value_infos.append(value_info_es)

        # 存储取值信息到es
        await self.value_es_repository.upsert_values(value_infos)

    async def _save_metric_info_to_meta_db(self, meta_config):
        # 封装指标列表
        metric_infos: list[MetricInfoMySQL] = []
        # 封装字段指标表信息
        column_metric_infos: list[ColumnMetricMySQL] = []

        for metric in meta_config.metrics:
            # 封装指标对象
            metric_info = MetricInfoMySQL(
                id=metric.name,
                name=metric.name,
                description=metric.description,
                relevant_columns=metric.relevant_columns,
                alias=metric.alias
            )
            metric_infos.append(metric_info)
            # 遍历指标关联的字段
            for relevant_column in metric.relevant_columns:
                #  封装指标字段中间表数据
                column_metric_info = ColumnMetricMySQL(
                    column_id=relevant_column,
                    metric_id=metric.name
                )
                column_metric_infos.append(column_metric_info)

        # 保存实现
        async with self.meta_mysql_repository.session.begin():
            self.meta_mysql_repository.save_metric_infos(metric_infos)
            self.meta_mysql_repository.save_column_metric_infos(column_metric_infos)

        return metric_infos

    def _convert_metric_info_from_mysql_to_qdrant(self, metric_info:MetricInfoMySQL):
        return MetricInfoQdrant(
            id=metric_info.id,
            name=metric_info.name,
            description=metric_info.description,
            relevant_columns=metric_info.relevant_columns,
            alias=metric_info.alias


        )

    async def _save_metric_info_to_qdrant(self, metric_infos:list[MetricInfoMySQL]):
        # 确保存储指标集合存在
        await self.metric_qdrant_repository.ensure_collection()

        # 封装指标结构
        points = []
        # 构建指标存储结构
        for metric_info in metric_infos:
            # name
            points.append({
                "id": uuid.uuid4(),
                "payload": self._convert_metric_info_from_mysql_to_qdrant(metric_info),
                "embedding_text": metric_info.name

            })
            # description
            points.append({
                "id": uuid.uuid4(),
                "payload": self._convert_metric_info_from_mysql_to_qdrant(metric_info),
                "embedding_text": metric_info.description

            })
            # alias
            for alia in metric_info.alias:
                points.append({

                    "id": uuid.uuid4(),
                    "payload": self._convert_metric_info_from_mysql_to_qdrant(metric_info),
                    "embedding_text": alia

                })

        # 获取指标所以的问题
        embeddings_texts = [point["embedding_text"] for point in points]

        # 向量列表
        embeddings = []
        # 定义批次
        batch_size = 20
        # 遍历获取批次
        for i in range(0, len(embeddings_texts), batch_size):
            # 获取批次
            batch_embeddings_texts = embeddings_texts[i:i + batch_size]
            # 转换向量
            batch_embeddings = await self.embeddings.aembed_documents(batch_embeddings_texts)
            # 收集向量
            embeddings.extend(batch_embeddings)

        # 获取id列表
        ids = [point["id"] for point in points]
        # 获取payload
        payloads = [point["payload"] for point in points]

        # 保存向量
        await self.metric_qdrant_repository.upsert_metric(ids, payloads, embeddings)
