import json
from random import randint

import pytest, pytest_asyncio
from fastapi import status
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from faker import Faker

from settings import Logger
from models import CustomerInfo, CustomerInfoUpdate
from services import CustomerInfoService
from data.sql_models import Customer


@pytest.fixture
def random_phone() -> str:
    return str(randint(1000000000, 9999999999))


@pytest.fixture
def customer_info_data(random_phone: str, faker: Faker) -> CustomerInfo:
    return {"phone": random_phone,
            "first_name": faker.first_name(),
            "middle_name": faker.first_name(),
            "last_name": faker.last_name()}


@pytest.fixture
def customer_info_model(customer_info_data: dict[str, str]) -> CustomerInfo:
    return CustomerInfo(**customer_info_data)


@pytest.fixture
def customer_info_service(session: AsyncSession,
                          customer: Customer) -> CustomerInfoService:
    return CustomerInfoService(session, customer)


@pytest_asyncio.fixture
async def customer_info(customer_info_service: CustomerInfoService,
                        customer_info_model: CustomerInfo) -> CustomerInfo:
    result = await customer_info_service.create_customer_info(customer_info_model)
    yield result


@pytest.fixture
def customer_info_update_data(faker: Faker) -> dict[str, str]:
    return {"last_name": faker.last_name()}


@pytest.fixture
def customer_info_update_model(
        customer_info_update_data: dict[str, str]
) -> CustomerInfoUpdate:
    return CustomerInfoUpdate(**customer_info_update_data)


class TestPostgreSQLConnection:
    @pytest.mark.asyncio
    async def test_get_session(self, session: AsyncSession) -> None:
        result = await session.execute(text("SELECT 1;"))
        value = result.one()
        assert value == (1,)


class TestCustomerInfoEndpoint:
    path = "/my/info"

    @pytest_asyncio.fixture(loop_scope="session", autouse=True)
    async def setUp(self, authenticated_client: AsyncClient) -> None:
        self.client = authenticated_client

    @pytest.mark.asyncio(loop_scope="session")
    async def test_get_returns_customer_info(
            self,
            customer_info: CustomerInfo,
            customer_info_data: dict[str, str]
    ) -> None:
        response = await self.client.get(self.path)
        content = json.loads(response.content.decode())

        assert response.status_code == status.HTTP_200_OK
        assert content == customer_info_data

        response = json.loads(response.content.decode())

    @pytest.mark.asyncio(loop_scope="session")
    async def test_creates_customer_info(self,
                                         customer_info_data: dict[str, str]):
        response = await self.client.post(self.path,
                                          json=customer_info_data)

        assert response.status_code == status.HTTP_201_CREATED
        response = json.loads(response.content.decode())
        assert customer_info_data == response

    @pytest.mark.asyncio(loop_scope="session")
    async def test_updates_customer_info(
            self,
            customer_info: CustomerInfo,
            customer_info_update_data: dict[str, str]
    ) -> None:
        response = await self.client.patch(self.path,
                                           json=customer_info_update_data)
        assert response.status_code == status.HTTP_200_OK
        response = json.loads(response.content.decode())
        assert customer_info_update_data["last_name"] == response["last_name"]


class TestCustomerInfoService:
    @pytest.fixture(autouse=True)
    def setUp(self, customer_info_service: CustomerInfoService) -> None:
        self.service = customer_info_service

    @pytest.mark.asyncio
    async def test_returns_customer_info(self,
                                         customer_info: CustomerInfo) -> None:
        info = await self.service.get_customer_info()
        assert info == customer_info


    @pytest.mark.asyncio
    async def test_creates_customer_info(self,
                                         customer_info_model: CustomerInfo):
        customer_info = await self.service.create_customer_info(customer_info_model)
        assert customer_info == customer_info_model

    @pytest.mark.asyncio
    async def test_updates_customer_info(
            self,
            customer_info: CustomerInfo,
            customer_info_update_model: CustomerInfoUpdate,
    ) -> None:
        updated_customer = await self.service.update_customer_info(
            customer_info_update_model
        )
        assert updated_customer.last_name == customer_info_update_model.last_name
