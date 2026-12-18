import yaml
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState
from app.agent.llm import model as llm
from app.agent.prompt.prompt_loader import load_prompt
from app.core.log import logger


async def generate_sql(state:DataAgentState,runtime:Runtime[DataAgentContext]):
    try:

        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "生成sql语句"})

        # 1.获取sql生成准备信息
        table_infos = state["table_infos"]
        metric_infos = state["metric_infos"]
        query = state["query"]
        date_info = state["date_info"]
        db_info = state["db_info"]
        # 2.对接大模型生成sql
        # 定义提示词模版
        prompt = PromptTemplate(template=await load_prompt("generate_sql"),
                                input_variables=["table_infos", "metric_infos", "query", "date_info", "db_info"])
        # 定义类型转化器
        output_parser = StrOutputParser()
        # 定义chain链
        chain = prompt | llm | output_parser
        # 执行chaIn链
        result = await chain.ainvoke({
            "query": query,
            "table_infos": yaml.dump(table_infos, allow_unicode=True, sort_keys=False),
            "metric_infos": yaml.dump(metric_infos, allow_unicode=True, sort_keys=False),
            "date_info": yaml.dump(date_info, allow_unicode=True, sort_keys=False),
            "db_info": yaml.dump(db_info, allow_unicode=True, sort_keys=False),
        })
        logger.info(f"生成sql语句：{result}")

        return {"sql": result}

    except Exception as e:
        logger.error(f"生成sql异常：{str(e)}")
        raise
