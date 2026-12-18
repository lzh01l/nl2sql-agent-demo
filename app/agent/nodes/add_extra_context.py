from datetime import datetime

from langgraph.runtime import Runtime

from app.agent.context import DataAgentContext
from app.agent.state import DataAgentState, DateInfoState
from app.core.log import logger


async def add_extra_context(state:DataAgentState,runtime:Runtime[DataAgentContext]):
    try:
        # 实现自定义内容输出
        writer = runtime.stream_writer
        writer({"stage": "补充额外上下文"})

        # 获取repository
        dw_mysql_repository = runtime.context["dw_mysql_repository"]

        # 1. 封装时间信息

        # 获取当前时间
        today = datetime.today()
        # 年月日
        date = today.strftime("%Y-%m-%d")
        # 季度
        quarter = f"Q{(today.month - 1) // 3 + 1}"
        # 星期
        weekday = today.strftime("%A")
        date_info = DateInfoState(
            date=date,
            quarter=quarter,
            weekday=weekday
        )

        # 2. 封装数据库信息
        # 查询方言和版本
        db_info: dict = await dw_mysql_repository.get_db_info()

        return {"date_info": date_info, "db_info": db_info}


    except Exception as e:
        logger.error(f"添加额外上下文异常:{str(e)}")
