import asyncio

import anyio
from fastapi import APIRouter
from fastapi.params import Depends
from starlette.responses import StreamingResponse

from app.api.dependencies import get_query_service
from app.api.schemas.query_schema import QuerySchema
from app.services.query_service import QueryService

query_router=APIRouter()

# # 模拟视频输出流生成器
# async def fake_video_streamer():
#     for i in range(1,11):
#
#         yield f"data: some {i} \n\n"
#         await asyncio.sleep(1)

@query_router.post("/api/query")
def query(query_schema:QuerySchema,service:QueryService =Depends(get_query_service)):


    return StreamingResponse(service.query(query_schema.query),media_type="text/event-stream")


# @query_router.post("/query")
# def query(query_schema:QuerySchema):
#
#     print(query_schema.query)
#
#     return StreamingResponse(fake_video_streamer())
