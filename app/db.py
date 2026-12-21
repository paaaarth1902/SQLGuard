from typing import Annotated, AsyncGenerator
from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.config import settings
from app.models import Base

async_engine = create_async_engine(settings.DATABASE_URL, pool_size=5, max_overflow=10, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(bind=async_engine, class_=AsyncSession, expire_on_commit=False)

async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

AsyncSessionDep = Annotated[AsyncSession, Depends(get_async_db)]

async def run_readonly_sql(sql: str, params: dict | None = None) -> list[dict]:
    async with AsyncSessionLocal() as session:
        async with session.begin():
            await session.execute(text("SET LOCAL statement_timeout='2000ms'")) #very psql coded
            await session.execute(text("SET TRANSACTION READ ONLY")) #very psql coded
            result = await session.execute(text(sql), params or {})
            return [dict(row) for row in result.mappings().all()]
        

def build_schema_context() -> str:
    lines = []

    for table in Base.metadata.tables.values():
        lines.append(f"Table {table.name}")
        for col in table.columns:
            fk = ""
            if col.foreign_keys:
                fk = " - " + list(col.foreign_keys)[0].target_fullname
            if col.comment:
                comment = f" ({col.comment})"
            else:
                comment = ""
            lines.append(f" - {col.name} {col.type} {fk} {comment}")
    
    return "\n".join(lines)