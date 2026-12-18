import asyncio

import yaml
from langchain_core.output_parsers import JsonOutputParser
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import model as llm
from app.agent.prompt.prompt_loader import load_prompt
from app.agent.state import DataAgentState
from app.core.log import logger
from langchain_core.prompts import PromptTemplate


async def  filter_metric(state:DataAgentState,runtime:Runtime[DataAgentContext]):

    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "过滤指标信息"})

        # 获取用户的问题
        query = state["query"]
        # 获取召回的表信息
        metric_infos = state["metric_infos"]

        # 定义提示词模版
        prompt = PromptTemplate(template=await load_prompt("filter_metric_info"),
                                input_variables=["query", "metric_infos"])

        # 定义类型转换器
        output_parser = JsonOutputParser()
        # 定义chain链
        chain = prompt | llm | output_parser
        # 执行chain链
        result = await chain.ainvoke({
            "query": query,
            "metric_infos": yaml.dump(metric_infos, allow_unicode=True, sort_keys=False)
        })

        print(result)
        """
        [
          "指标一",
          "指标二"
        ]

        """
        # 过滤现有召回数据
        for metric_info in metric_infos[:]:
            # 获取指标名称
            metric_name =metric_info["name"]
            # 判断是否存在
            if metric_name not in result:
                metric_infos.remove(metric_info)

        logger.info(f"过滤指标信息：{metric_infos}")

        return {"metric_infos": metric_infos}

    except Exception as e:
        logger.info(f"过滤指标信息异常：{str(e)}")
        raise
