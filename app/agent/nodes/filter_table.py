import asyncio

import yaml
from langchain_core.output_parsers import JsonOutputParser
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import model as llm
from app.agent.prompt.prompt_loader import load_prompt
from app.agent.state import DataAgentState, TableInfoState
from app.core.log import logger
from langchain_core.prompts import PromptTemplate


async def filter_table(state: DataAgentState, runtime: Runtime[DataAgentContext]):
    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "过滤表信息"})

        # 获取用户的问题
        query = state["query"]
        # 获取召回的表信息
        table_infos: list[TableInfoState] = state["table_infos"]

        # 定义提示词模版
        prompt = PromptTemplate(template=await load_prompt("filter_table_info"),
                                input_variables=["query", "table_infos"])

        # 定义类型转换器
        output_parser = JsonOutputParser()
        # 定义chain链
        chain = prompt | llm | output_parser
        # 执行chain链
        result = await chain.ainvoke({
            "query": query,
            "table_infos": yaml.dump(table_infos, allow_unicode=True, sort_keys=False)
        })

        print(result)
        """
        {
            "表名1":["字段1", "字段2", "..."],
            "表名2":["字段1", "字段2", "..."]
        }

        """
        # 过滤现有召回数据
        for table_info in table_infos[:]:
            # 获取表名
            table_name = table_info["name"]
            # 判读是否存在过滤结果中
            if table_name not in result:
                # 移除召回列表中无关的表信息
                table_infos.remove(table_info)
            else:
                # 获取过滤返回的字段列表
                select_columns = result[table_name]
                # 获取当前表对应的所有字段 table_info[columns]
                # ColumnInfoState
                for column_info in table_info["columns"][:]:
                    # 获取字段名称
                    column_name = column_info["name"]
                    # 判断是否存在
                    if column_name not in select_columns:
                        # 移除业务无关的字段对象
                        table_info["columns"].remove(column_info)

        logger.info(f"过滤表信息：{table_infos}")

        return {"table_infos": table_infos}

    except Exception as e:
        logger.info(f"过滤表信息异常：{str(e)}")
        raise
