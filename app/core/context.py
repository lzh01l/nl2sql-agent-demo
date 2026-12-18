from contextvars import ContextVar

# 异步任务的上下文变量
request_id_ctx_var=ContextVar("request_id")
