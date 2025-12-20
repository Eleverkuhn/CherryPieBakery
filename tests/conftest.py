import contextlib
import json
from collections.abc import AsyncGenerator

import pytest, pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import (AsyncSession,
                                    create_async_engine,
                                    async_sessionmaker)
from faker import Faker

from settings import load_env
from main import app
from services import get_user_manager
from models import CustomerCreate
from data.db_connection import get_async_session
from data.sql_models import Base, Customer, get_user_db

env = load_env()

TEST_DB_URL_SYNC = (f"postgresql+psycopg://{env.postgres_user}:"f"{env.postgres_password}"
                    f"@{env.postgres_host}:{env.postgres_test_port}/{env.postgres_test_db}")

TEST_DB_URL_ASYNC = (f"postgresql+asyncpg://{env.postgres_user}:"f"{env.postgres_password}"
                     f"@{env.postgres_host}:{env.postgres_test_port}/{env.postgres_test_db}")

engine = create_async_engine(TEST_DB_URL_ASYNC, echo=False)
async_session_maker = async_sessionmaker(engine,
                                         expire_on_commit=False)


async def test_session() -> AsyncGenerator[AsyncSession]:
    async with async_session_maker() as session:
        yield session


@pytest.fixture(autouse=True)
def override_session():
    app.dependency_overrides[get_async_session] = test_session
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client() -> type[AsyncClient]:
    return AsyncClient


@pytest.fixture(scope="session", autouse=True)
def create_db():
    engine = create_engine(TEST_DB_URL_SYNC)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest_asyncio.fixture
async def test_engine():
    engine = create_async_engine(TEST_DB_URL_ASYNC, echo=False)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def session(test_engine) -> AsyncGenerator[AsyncSession]:
    async_session_maker = async_sessionmaker(test_engine,
                                             expire_on_commit=False)
    async with async_session_maker() as session:
        yield session


@pytest_asyncio.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport,
                           base_url="http://test") as client:
        yield client


@pytest.fixture
def faker() -> Faker:
    return Faker("ru_RU")


@pytest.fixture
def customer_data(faker: Faker) -> dict[str, str | bool]:
    return {"email": faker.email(), "password": faker.password()}


@pytest_asyncio.fixture
async def create_customer(session: AsyncSession,
                          customer_data: dict[str, str | bool]) -> Customer:
    get_user_db_context = contextlib.asynccontextmanager(get_user_db)
    get_user_manager_context = contextlib.asynccontextmanager(get_user_manager)
    async with get_user_db_context(session) as user_db:
        async with get_user_manager_context(user_db) as user_manager:
            customer = await user_manager.create(CustomerCreate(**customer_data))
            return customer


@pytest_asyncio.fixture
async def customer(session: AsyncSession, create_customer: Customer) -> Customer:
    yield create_customer
    await session.delete(create_customer)
    await session.commit()


@pytest.fixture
def login_data(customer_data: dict[str, str],
               customer: Customer) -> dict[str, str]:
    return {"username": customer_data["email"],
            "password": customer_data["password"]}


@pytest_asyncio.fixture(loop_scope="session")
async def access_token(async_client: AsyncClient,
                       login_data: dict[str, str]) -> str:
    response = await async_client.post("/auth/login", data=login_data)
    access_token = json.loads(response.content.decode())["access_token"]
    return access_token


@pytest_asyncio.fixture(loop_scope="session")
async def authenticated_client(async_client: AsyncClient,
                               access_token: str) -> AsyncClient:
    async_client.headers = {"Authorization": f"Bearer {access_token}"}
    yield async_client
    async_client.headers.pop("Authorization")
