import asyncio

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.llm import model as llm
from app.agent.state import DataAgentState
from app.core.log import logger
from app.models.qdrant.metric_info_qdrant import MetricInfoQdrant
from app.agent.prompt.prompt_loader import load_prompt


async def  recall_metric(state:DataAgentState,runtime:Runtime[DataAgentContext]):
    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "召回指标信息"})
        # 获取用户问题
        query =state["query"]
        # 获取关键字
        keywords=state["keywords"]

        # 获取客户端对象
        embeddings=runtime.context["embeddings"]
        qdrant_client_manager=runtime.context["metric_qdrant_repository"]

        # 1.扩展关键字
        # 定义提示词模版
        prompt = PromptTemplate(template=await load_prompt("extend_keywords_for_metric_recall"),input_variables=["query"])
        # 定义转换对象
        output_parser=JsonOutputParser()
        # 定义chain链
        chain = prompt | llm |output_parser
        # 执行chain链
        result = await chain.ainvoke({"query":query})
        # 合并关键字
        keywords = list(set(keywords+result))

        # 定义指标封装字典
        retrieved_metrics_map:dict[str, MetricInfoQdrant] = {}
        # 2.召回指标
        for keyword in keywords:
            # 转化向量
            embedding=await embeddings.aembed_query(keyword)
            # 执行查询
            payloads:list[MetricInfoQdrant]=await qdrant_client_manager.search(embedding)
            # 遍历查询结果
            for payload in payloads:
                # 获取指标id
                metric_id = payload["id"]
                # 判断是否已经被召回
                if metric_id not in retrieved_metrics_map:
                    retrieved_metrics_map[metric_id]=payload

        # 获取指标列表
        retrieved_metrics=list(retrieved_metrics_map.values())

        logger.info(f"召回指标列表：{list(retrieved_metrics_map.keys())}")
        return {"retrieved_metrics": retrieved_metrics}
    except Exception as e:

        logger.error(f"召回指标异常:{str(e)}")
        raise
