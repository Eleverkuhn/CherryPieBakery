import uuid
from typing import override

import redis.asyncio
from fastapi import Depends, Request
from fastapi_users import BaseUserManager, FastAPIUsers, UUIDIDMixin
from fastapi_users.authentication import (AuthenticationBackend,
                                          BearerTransport,
                                          RedisStrategy)
from fastapi_users.db import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession

import models
from settings import load_env, Logger
from data.sql_models import Customer, CustomerInfo, get_user_db
from data.repositories import CustomerInfoRepository

env = load_env()


class UserManager(UUIDIDMixin, BaseUserManager[Customer, uuid.UUID]):
    reset_password_token_secret = env.secret
    verification_token_secret = env.secret
    # TODO: add logging on register and other built-in methods

    @override
    async def on_after_register(self,
                                user: Customer,
                                request: Request | None = None) -> None:
        Logger().get().info(f"Customer {user.email} has registered")


class Auth:
    token_life_time = 3600

    def __init__(self) -> None:
        self.bearer_transport = BearerTransport(tokenUrl="auth/login")
        self.redis = redis.asyncio.from_url(
            f"redis://:{env.redis_password}@{env.redis_host}:{env.redis_port}",
            decode_responses=True
        )

    @property
    def auth_backend(self) -> AuthenticationBackend:
        return AuthenticationBackend(name="redis",
                                     transport=self.bearer_transport,
                                     get_strategy=self.get_strategy)

    def get_strategy(self) -> RedisStrategy:
        return RedisStrategy(self.redis, lifetime_seconds=self.token_life_time)

    @property
    def fastapi_users(self) -> FastAPIUsers:
        return FastAPIUsers[Customer, uuid.UUID](get_user_manager,
                                                 [self.auth_backend])

    @property
    def current_active_user(self) -> None:
        return self.fastapi_users.current_user(active=True)


async def get_user_manager(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    yield UserManager(user_db)


class CustomerInfoService:
    def __init__(self, session: AsyncSession, customer: Customer) -> None:
        self.repository = CustomerInfoRepository(session)
        self.customer = customer

    async def get_customer_info(self) -> models.CustomerInfo:
        customer_info = await self.repository.get(self.customer.id)
        return self._construct_return_model(customer_info)

    async def create_customer_info(
            self, create_data: models.CustomerInfo
    ) -> models.CustomerInfo:
        create_data = create_data.model_dump()
        create_data.update({"customer_id": self.customer.id})

        customer_info = await self.repository.create(create_data)

        return self._construct_return_model(customer_info)

    async def update_customer_info(
            self, update_data: models.CustomerInfoUpdate
    ) -> models.CustomerInfo:
        updated_customer_info = await self.repository.update(self.customer.id,
                                                             update_data.model_dump())
        return self._construct_return_model(updated_customer_info)

    def _construct_return_model(self, customer_info: CustomerInfo) -> models.CustomerInfo:
        return models.CustomerInfo(phone=customer_info.phone,
                                   first_name=customer_info.first_name,
                                   middle_name=customer_info.middle_name,
                                   last_name=customer_info.last_name)
