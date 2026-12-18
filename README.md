# NL2SQL Agent 演示项目

这是一个基于元数据检索的自然语言问数示例。当前仓库使用**电商数仓表结构**演示流程，业务数据行和真实服务凭证未公开；它不是港口设备业务库的完整代码。

## 代码结构

- `app/`：FastAPI 接口、LangGraph 工作流、数据库与检索服务客户端。
- `prompts/`：关键词扩展、过滤、SQL 生成与校正提示词。
- `conf/meta_config.yaml`：示例表、字段和指标的业务元数据配置。
- `docker/mysql/*.sql`：演示用建表结构，不含业务数据行。
- `pyproject.toml`、`uv.lock`：依赖声明及锁文件；不包含本地虚拟环境。

## 本地准备

1. 安装 Python 3.11 和 uv，在仓库根目录运行 `uv sync`。
2. 将 `conf/app_config.example.yaml` 复制为 `conf/app_config.yaml`。此文件被 Git 忽略；配置用 OmegaConf 从环境变量读取 `MYSQL_ROOT_PASSWORD` 和 `DEEPSEEK_API_KEY`。
3. 准备 MySQL、Qdrant、Elasticsearch 8.19.10 和 Embedding 服务。`docker/docker-compose.yaml` 可作为本地服务配置，但不包含模型权重和 IK 插件包：如使用该 Compose 配置，需要先将 BAAI/bge-large-zh-v1.5 模型放到 `docker/embedding/bge-large-zh-v1.5/`，将与 Elasticsearch 8.19.10 匹配的 IK 插件 ZIP 放到 `docker/elasticsearch/plugins/`，并在 `docker/` 目录将 `.env.example` 复制为 `.env`、设置本地密码后运行 `docker compose up -d`。
4. 建表脚本只提供结构。请自行加载可公开的演示数据，再运行 `uv run python -m app.scripts.build_meta_knowledge -c conf/meta_config.yaml` 构建元数据索引。启动接口可运行 `uv run uvicorn main:app --reload`。

## 当前实现边界

工作流包括字段、指标、取值召回，以及 SQL 生成、EXPLAIN 校验和一次校正。当前图中校正后直接执行，没有实现多轮重新校验。EXPLAIN 通过也不代表业务统计口径必然正确。

## 公开说明

本仓库不包含数据库密码、模型 API Key、本地日志、虚拟环境、模型权重、下载的插件包、个人讲解笔记或业务数据行。请勿将真实凭证写进配置后提交。
