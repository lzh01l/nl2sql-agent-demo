import asyncio
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState, TableInfoState, MetricInfoState, ColumnInfoState
from app.core.log import logger
from app.models.es.value_info_es import ValueInfoEs
from app.models.mysql.column_info_mysql import ColumnInfoMySQL
from app.models.mysql.table_info_mysql import TableInfoMySQL
from app.models.qdrant.column_info_qdrant import ColumnInfoQdrant
from app.models.qdrant.metric_info_qdrant import MetricInfoQdrant


async def merge_retrieved_info(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "合并多路召回"})

        # 获取召回的字段列表
        retrieved_columns: list[ColumnInfoQdrant] = state["retrieved_columns"]
        # 获取召回的取值列表
        retrieved_values: list[ValueInfoEs] = state["retrieved_values"]
        # 获取召回的指标列表
        retrieved_metrics: list[MetricInfoQdrant] = state["retrieved_metrics"]

        # 定义封装表信息的列表
        table_infos: list[TableInfoState] = []

        # 获取repository
        meta_mysql_repository = runtime.context["meta_mysql_repository"]

        # 1.调整召回的字段列表，便于判断和去重
        #  字典  key  字段id   value 字段对象
        retrieved_columns_map: dict[str, ColumnInfoQdrant] = {retrieved_column["id"]: retrieved_column for
                                                              retrieved_column in retrieved_columns}

        # 2.遍历召回指标列表，获取并判断对应的字段是否被召回，补充
        for retrieved_metric in retrieved_metrics:
            # 获取指标关联的字段
            relevant_columns = retrieved_metric["relevant_columns"]
            # 遍历关联字段列表
            for relevant_column in relevant_columns:
                # 判断是否被召回
                if relevant_column not in retrieved_columns_map:
                    # 根据字段id查询字段信息
                    column: ColumnInfoMySQL = await meta_mysql_repository.get_column_info_by_id(relevant_column)
                    # 补充到字段map中
                    retrieved_columns_map[relevant_column] = convert_column_info_from_mysql_to_qdrant(column)

        # 3.遍历召回取值列表，获取并判断取值对应的字段是否存在，补充同时建立字段和取值的关系examples
        # 遍历所有取值
        for retrieved_value in retrieved_values:
            # 获取字段取值
            column_value = retrieved_value["value"]
            # 获取字段id
            column_id = retrieved_value["column_id"]
            # 判断
            if column_id not in retrieved_columns_map:
                # 查询根据字段id查询字段对象
                column: ColumnInfoMySQL = await meta_mysql_repository.get_column_info_by_id(column_id)
                # 补充到字段map中
                retrieved_columns_map[column_id] = convert_column_info_from_mysql_to_qdrant(column)

            # 判断当前取值是否已经存在对应字段的examples中
            if column_value not in retrieved_columns_map[column_id]["examples"]:
                # 存储当前取值到字段对应的examples属性的列表中
                retrieved_columns_map[column_id]["examples"].append(column_value)

        # 4.调整整合好的字段的结果为 表id ->字段[]的结果
        table_info_map: dict[str, list[ColumnInfoQdrant]] = {}
        # 遍历字段信息
        for column in retrieved_columns_map.values():
            # 获取对应表的ID
            table_id = column["table_id"]
            # 判断当前字段对应的表是否存在
            if table_id not in table_info_map:
                # 为该字段对应的表的字段列表初始化
                table_info_map[table_id] = []
            #  简历字段和表的对应关系
            table_info_map[table_id].append(column)

        # 5. 根据表查询当前和业务相关的主外键，建立表和表的关系描述
        for table_id in table_info_map.keys():
            # 查询当前表的主外键
            key_columns: list[ColumnInfoMySQL] = await meta_mysql_repository.get_column_key_by_table_id(table_id)
            # 遍历主外键列表
            for key_column in key_columns:
                # 获取字段ID
                key_column_id = key_column.id
                # 获取当前表对应的所有字段ID
                column_ids = [column["id"] for column in table_info_map[table_id]]
                # 判断是否存在
                if key_column_id not in column_ids:
                    # 当前查询的主外键没有在对应的字典中，需要添加
                    table_info_map[table_id].append(convert_column_info_from_mysql_to_qdrant(key_column))

        # 6.完善表信息和字段关联到表columns
        for table_id, columns in table_info_map.items():
            # 根据表ID查询表信息
            table_info_mysql: TableInfoMySQL = await meta_mysql_repository.get_table_info_by_id(table_id)

            # 转换类型 column_info_qdrant-->column_info_state
            columns_state = [convert_column_info_from_qdrant_to_state(column) for column in columns]

            # 封装表数据
            table_infos_state = TableInfoState(
                name=table_info_mysql.name,
                role=table_info_mysql.role,
                description=table_info_mysql.description,
                columns=columns_state
            )
            # 收集封装表数据
            table_infos.append(table_infos_state)

        logger.info(f"合并后的表信息：{table_infos}")
        # 二 指标信息处理
        metric_infos: list[MetricInfoState] = [MetricInfoState(**retrieved_metric) for retrieved_metric in
                                               retrieved_metrics]

        logger.info(f"合并后的指标信息：{metric_infos}")

        return {"table_infos": table_infos, "metric_infos": metric_infos}

    except Exception as e:
        logger.error(f"合并多路召回异常：{str(e)}")
        raise


def convert_column_info_from_mysql_to_qdrant(column_info):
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


def convert_column_info_from_qdrant_to_state(column: ColumnInfoQdrant):
    return ColumnInfoState(**column)
