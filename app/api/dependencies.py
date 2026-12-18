from elasticsearch import AsyncElasticsearch
from fastapi import Depends
from langchain_huggingface import HuggingFaceEndpointEmbeddings
from qdrant_client import AsyncQdrantClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients.embedding_client_manager import embedding_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import meta_mysql_client_manager, dw_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.repositories.es.value_es_repository import ValueEsRepository
from app.repositories.mysql.dw_mysql_repository import DwMysqlRepository
from app.repositories.mysql.meta_mysql_repository import MetaMysqlRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository
from app.services.query_service import QueryService


async def get_embeddings():
    return embedding_client_manager.embeddings

async def get_qdrant_client():
    return qdrant_client_manager.client

async def get_column_qdrant_repository( client:AsyncQdrantClient=Depends(get_qdrant_client)):
    return ColumnQdrantRepository(client)

async def get_meta_session():
    async with meta_mysql_client_manager.session_factory() as session:
        yield  session

async def get_meta_mysql_repository(session:AsyncSession=Depends(get_meta_session)):
    return MetaMysqlRepository(session)


async def get_dw_session():
    async with dw_mysql_client_manager.session_factory() as session:
        yield  session

async def get_dw_mysql_repository(session:AsyncSession=Depends(get_dw_session)):
    return DwMysqlRepository(session)

async def get_es_client():
    return es_client_manager.client

async def get_value_es_repository(client:AsyncElasticsearch=Depends(get_es_client)):
    return ValueEsRepository(client)

async def get_metric_qdrant_repository(client:AsyncQdrantClient=Depends(get_qdrant_client)):
    return MetricQdrantRepository(client)

async def get_query_service(
        embeddings: HuggingFaceEndpointEmbeddings =Depends(get_embeddings),
        column_qdrant_repository: ColumnQdrantRepository=Depends(get_column_qdrant_repository),
        meta_mysql_repository:MetaMysqlRepository=Depends(get_meta_mysql_repository),
        dw_mysql_repository: DwMysqlRepository=Depends(get_dw_mysql_repository),
        value_es_repository:ValueEsRepository=Depends(get_value_es_repository),
        metric_qdrant_repository:MetricQdrantRepository=Depends(get_metric_qdrant_repository)

):

    return QueryService(
        embeddings=embeddings,
        column_qdrant_repository=column_qdrant_repository,
        meta_mysql_repository=meta_mysql_repository,
        dw_mysql_repository=dw_mysql_repository,
        value_es_repository=value_es_repository,
        metric_qdrant_repository=metric_qdrant_repository

    )
