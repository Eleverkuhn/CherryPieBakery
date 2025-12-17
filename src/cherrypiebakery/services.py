import uuid
from typing import override

import redis.asyncio
from fastapi import Depends, Request
from fastapi_users import BaseUserManager, FastAPIUsers, UUIDIDMixin
from fastapi_users.authentication import (AuthenticationBackend,
                                          BearerTransport,
                                          RedisStrategy)
from fastapi_users.db import SQLAlchemyUserDatabase

from settings import load_env, Logger
from data.sql_models import Customer, get_user_db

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
