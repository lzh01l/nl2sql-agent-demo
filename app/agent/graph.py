import asyncio

from langgraph.graph import START,StateGraph,END

from app.agent.context import DataAgentContext
from app.agent.nodes.validate_sql import validate_sql
from app.agent.nodes.add_extra_context import add_extra_context
from app.agent.nodes.correct_sql import correct_sql
from app.agent.nodes.execute_sql import execute_sql
from app.agent.nodes.extract_keywords import extract_keywords
from app.agent.nodes.filter_metric import filter_metric
from app.agent.nodes.filter_table import filter_table
from app.agent.nodes.generate_sql import generate_sql
from app.agent.nodes.merge_retrieved_info import merge_retrieved_info
from app.agent.nodes.recall_column import recall_column
from app.agent.nodes.recall_metric import recall_metric
from app.agent.nodes.recall_value import recall_value
from app.agent.state import DataAgentState
from app.clients.embedding_client_manager import embedding_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import meta_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.repositories.es.value_es_repository import ValueEsRepository
from app.repositories.mysql.meta_mysql_repository import MetaMysqlRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository

builder=StateGraph(state_schema=DataAgentState,context_schema=DataAgentContext)

builder.add_node("extract_keyword",extract_keywords)
builder.add_node("recall_column",recall_column)
builder.add_node("recall_metric",recall_metric)
builder.add_node("recall_value",recall_value)
builder.add_node("merge_retrieved_info",merge_retrieved_info)
builder.add_node("filter_metric",filter_metric)
builder.add_node("filter_table",filter_table)
builder.add_node("add_extra_context",add_extra_context)
builder.add_node("generate_sql",generate_sql)
builder.add_node("validate_sql",validate_sql)
builder.add_node("correct_sql",correct_sql)
builder.add_node("execute_sql",execute_sql)

builder.add_edge(START,"extract_keyword")
builder.add_edge("extract_keyword","recall_column")
builder.add_edge("extract_keyword","recall_metric")
builder.add_edge("extract_keyword","recall_value")
builder.add_edge("recall_metric","merge_retrieved_info")
builder.add_edge("recall_column","merge_retrieved_info")
builder.add_edge("recall_value","merge_retrieved_info")
builder.add_edge("merge_retrieved_info","filter_table")
builder.add_edge("merge_retrieved_info","filter_metric")
builder.add_edge("filter_table","add_extra_context")
builder.add_edge("filter_metric","add_extra_context")
builder.add_edge("add_extra_context","generate_sql")
builder.add_edge("generate_sql","validate_sql")

def routing_function(state):
    if state.get("error") is None:
        return "execute_sql"
    else:
        return "correct_sql"

builder.add_conditional_edges(
    "validate_sql",
    routing_function,
    {"correct_sql":"correct_sql","execute_sql":"execute_sql"},
)
builder.add_edge("correct_sql","execute_sql")
builder.add_edge("execute_sql",END)
graph=builder.compile()
# print(graph.get_graph().draw_ascii())

if __name__ == '__main__':

    async def test():

        # 获取客户端对象
        embedding_client_manager.init()
        qdrant_client_manager.init()
        es_client_manager.init()
        meta_mysql_client_manager.init()

        # 创建状态对象

        async with meta_mysql_client_manager.session_factory() as meta_session:
            state = DataAgentState(query="统计华北地区买了多少钱")
            # 创建repository
            column_qdrant_repository=ColumnQdrantRepository(qdrant_client_manager.client)
            metric_qdrant_repository=MetricQdrantRepository(qdrant_client_manager.client)
            value_es_repository=ValueEsRepository(es_client_manager.client)
            meta_mysql_repository=MetaMysqlRepository(meta_session)
            # 创建上下文对象
            context = DataAgentContext(
                embeddings=embedding_client_manager.embeddings,
                column_qdrant_repository=column_qdrant_repository,
                metric_qdrant_repository=metric_qdrant_repository,
                value_es_repository=value_es_repository,
                meta_mysql_repository=meta_mysql_repository
            )
            # 执行graph
            async for chunk in graph.astream(input=state,context=context,stream_mode="custom"):
                print(chunk)

        # 释放资源
        await qdrant_client_manager.close()
        await es_client_manager.close()
        await meta_mysql_client_manager.close()

    asyncio.run(test())
