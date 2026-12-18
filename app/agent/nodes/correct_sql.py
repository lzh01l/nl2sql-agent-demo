import yaml
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.prompt.prompt_loader import load_prompt
from app.agent.state import DataAgentState
from app.core.log import logger
from app.agent.llm import model as llm

async def correct_sql(state:DataAgentState,runtime:Runtime[DataAgentContext]):
    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "校正sql语句"})

        # 1.获取sql生成准备信息
        table_infos = state["table_infos"]
        metric_infos = state["metric_infos"]
        query = state["query"]
        date_info = state["date_info"]
        db_info = state["db_info"]
        sql = state["sql"]
        # sql = ("SELT dr.region_name AS 地区, UM(fo.order_amount) AS 销售额 "
        #        "FOM fact_order fo JN dim_region dr ON fo.region_id = dr.region_id "
        #        "GRUP  dr.region_name;")
        error = state["error"]
        # 2.对接大模型生成sql
        # 定义提示词模版
        prompt = PromptTemplate(template=await load_prompt("correct_sql"),
                                input_variables=["table_infos", "metric_infos", "query", "date_info", "db_info", "sql",
                                                 "error"])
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
            "sql": sql,
            "error": error
        })
        logger.info(f"校正sql语句：{result}")

        return {"sql": result}

    except Exception as e:
        logger.error(f"校正sql异常：{str(e)}")
        raise
