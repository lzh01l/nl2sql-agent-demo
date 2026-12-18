from typing import TypedDict, Optional
from app.models.es.value_info_es import ValueInfoEs
from app.models.mysql.table_info_mysql import TableInfoMySQL
from app.models.qdrant.column_info_qdrant import ColumnInfoQdrant
from app.models.qdrant.metric_info_qdrant import MetricInfoQdrant



#列信息的封装列表
class ColumnInfoState(TypedDict):
    name:str
    type:str
    role:str
    examples:list
    description:str
    alias:str


class TableInfoState(TypedDict):
    name:str
    role:str
    description:str
    columns:list[ColumnInfoState]


class MetricInfoState(TypedDict):
    name:str
    description:str
    retrieved_columns:list[str]
    alias:str

class DateInfoState(TypedDict):
    date: str
    weekday: str
    quarter: str


class DBInfoState(TypedDict):
    version: str
    dialect: str

class DataAgentState(TypedDict):
    query: str
    error: None
    keywords: list[str]
    retrieved_columns: list[ColumnInfoQdrant]
    retrieved_metrics: list[MetricInfoQdrant]
    retrieved_values: list[ValueInfoEs]
    table_infos:list[TableInfoState]
    metric_infos:list[MetricInfoState]
    date_info: DateInfoState
    db_info: DBInfoState
    sql: str
