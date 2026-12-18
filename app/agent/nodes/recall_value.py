import asyncio

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import model as llm
from app.agent.state import DataAgentState
from app.core.log import logger
from app.models.es.value_info_es import ValueInfoEs
from app.agent.prompt.prompt_loader import load_prompt


async def  recall_value(state:DataAgentState,runtime:Runtime[DataAgentContext]):

    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "召回取值信息"})
        # 获取用户问题
        query = state["query"]
        # 获取关键字
        keywords = state["keywords"]
        # 获取客户端对象
        value_es_repository=runtime.context["value_es_repository"]

        # 1.扩展关键字
        # 定义提示词模版
        prompt = PromptTemplate(template=await load_prompt("extend_keywords_for_value_recall"),
                                input_variables=["query"])
        # 定义转换对象
        output_parser = JsonOutputParser()
        # 定义chain链
        chain = prompt | llm | output_parser
        # 执行chain链
        result = await chain.ainvoke({"query": query})
        # 合并关键字
        keywords = list(set(keywords + result))

        # 定义指标封装字典
        retrieved_value_map: dict[str, ValueInfoEs] = {}
        # 2.召回指标
        for keyword in keywords:
            # 执行查询
            values: list[ValueInfoEs] = await value_es_repository.search(keyword)
            # 遍历查询结果
            for value in values:
                # 获取取值id
                value_id = value["id"]
                # 判断是否已经被召回
                if value_id not in retrieved_value_map:
                    retrieved_value_map[value_id] = value

        # 获取指标列表
        retrieved_values= list(retrieved_value_map.values())

        logger.info(f"召回取值列表：{list(retrieved_value_map.keys())}")
        return {"retrieved_values": retrieved_values}
    except Exception as e:

        logger.error(f"召回取值异常:{str(e)}")
        raise
