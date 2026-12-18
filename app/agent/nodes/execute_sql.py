from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState
from app.core.log import logger


async def execute_sql(state:DataAgentState,runtime:Runtime[DataAgentContext]):
    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "执行sql语句"})
        # 获取sql
        sql = state["sql"]

        # 获取repository
        dw_mysql_repository = runtime.context["dw_mysql_repository"]
        # 校验sql
        result = await dw_mysql_repository.execute_sql(sql)

        logger.info(f"执行sql成功{result}")

        writer({"result": result})
    except Exception as e:
        logger.error(f"执行sql异常{str(e)}")
        raise
