import re

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db import Base, get_db
from app.main import app
from app.models import User
from app.security import hash_password


@pytest_asyncio.fixture
async def test_engine(tmp_path):
    db_path = tmp_path / "test.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def session_factory(test_engine):
    return async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest_asyncio.fixture
async def client(session_factory):
    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def seeded_users(session_factory):
    async with session_factory() as session:
        alice = User(
            email="alice@example.com",
            password_hash=hash_password("alice-pass"),
            role="admin",
        )
        bob = User(
            email="bob@example.com",
            password_hash=hash_password("bob-pass"),
            role="user",
        )
        session.add_all([alice, bob])
        await session.commit()
        await session.refresh(alice)
        await session.refresh(bob)
        return alice, bob


async def csrf_token(client: AsyncClient, path: str) -> str:
    response = await client.get(path)
    match = re.search(r'name="csrf" value="([^"]+)"', response.text)
    assert match, f"CSRF token not found on {path}"
    return match.group(1)


async def login(client: AsyncClient, email: str, password: str) -> None:
    token = await csrf_token(client, "/login")
    response = await client.post(
        "/login",
        data={"email": email, "password": password, "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303, response.text


async def logout(client: AsyncClient) -> None:
    token = await csrf_token(client, "/")
    response = await client.post(
        "/logout",
        data={"csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303, response.text
