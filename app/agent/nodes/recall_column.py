
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from langgraph.runtime import Runtime

from app.agent.llm import model as llm
from app.agent.context import DataAgentContext
from app.agent.prompt.prompt_loader import load_prompt
# from app.agent.llm import llm
from app.agent.state import DataAgentState
from app.core.log import logger
from app.models.qdrant.column_info_qdrant import ColumnInfoQdrant


async def  recall_column(state:DataAgentState,runtime:Runtime[DataAgentContext]):
    # 实现自定义内容输出
    writer = runtime.stream_writer
    writer({"stage": "召回字段信息"})
    try:
        # 获取嵌入模型客户端
        embeddings=runtime.context["embeddings"]
        column_qdrant_repository=runtime.context["column_qdrant_repository"]

        # 获取关键字列表
        keywords:list[str]=state["keywords"]
        query=state["query"]

        # 扩展关键字
        # 1.1 定义提示词模版
        prompt=PromptTemplate(template=await load_prompt("extend_keywords_for_column_recall"),input_variables=["query"])
        # 1.2 定义转换对象
        output_parser=JsonOutputParser()
        # 1.3 构建执行链
        chain= prompt | llm | output_parser
        # 1.4 执行chain链
        result:list[str]=await chain.ainvoke({"query":query})
        # 合并关键字
        keywords=list(set(keywords+result))
        logger.info(f"字段扩展后：{keywords}")

        # 定义召回字段列表   key:字段id  value:字段对象
        retrieved_columns_map:dict[str,ColumnInfoQdrant]={}
        # 遍历关键字召回字段
        for keyword in keywords:
            # 转换向量
            embedding=await embeddings.aembed_query(keyword)
            # 匹配关键字
            payloads:list[ColumnInfoQdrant]=await column_qdrant_repository.search(embedding)
            # 收集字段数据 payload=召回的字段对象
            for payload in payloads:
                # 获取字段id
                column_id=payload["id"]
                # 判断是否已经被召回
                if column_id not in retrieved_columns_map:
                    # 存储当前召回的字段
                    retrieved_columns_map[column_id]=payload

            # print(payloads)

        # 获取召回字段列表
        retrieved_columns:list[ColumnInfoQdrant]=list(retrieved_columns_map.values())

        logger.info(f"召回字段列表：{list(retrieved_columns_map.keys())}")

        return {"retrieved_columns":retrieved_columns}
    except Exception as e :
        logger.error(f"召回字段异常:{str(e)}")
        raise
