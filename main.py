import uuid

from fastapi import FastAPI,Request

from app.api.routers.query_router import query_router
from app.core.context import request_id_ctx_var
from app.core.lifespan import lifespan

# 创建fastapi实例对象
app = FastAPI(lifespan=lifespan)

# 加载查询路由
app.include_router(query_router)

@app.middleware("http")
async def set_request_id(request: Request, call_next):
    # 为异步任务添加唯一id
    # 获取用户ID，作为唯一标识
    request_id_ctx_var.set(uuid.uuid4())
    # 放行操作
    response = await call_next(request)

    return response