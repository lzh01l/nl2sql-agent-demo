from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState
from app.core.log import logger


async def validate_sql(state:DataAgentState,runtime:Runtime[DataAgentContext]):
    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "校验sql语句"})
        # 获取sql
        sql = state["sql"]
        # sql = ("SELT dr.region_name AS 地区, UM(fo.order_amount) AS 销售额 "
        #        "FOM fact_order fo JN dim_region dr ON fo.region_id = dr.region_id "
        #        "GRUP  dr.region_name;")
        # 获取repository
        dw_mysql_repository = runtime.context["dw_mysql_repository"]
        # 校验sql
        await dw_mysql_repository.validate_sql(sql)

        logger.info("sql校验成功")
        return {"error": None}
    except Exception as e:
        logger.error(e)
        return {"error": str(e)}
