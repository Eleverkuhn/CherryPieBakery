from abc import ABC, abstractmethod
from typing import override

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from data.sql_models import Base, CustomerInfo


class RepositoryInterface[T](ABC):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session


class RepositoryCreateInterface[T](RepositoryInterface):
    @abstractmethod
    def create(self, create_data: dict) -> T:
        raise NotImplementedError

    async def _refresh(self, entry: Base) -> None:
        await self.session.commit()
        await self.session.refresh(entry)


class RepositoryGetInterface[T](RepositoryInterface):
    @abstractmethod
    def get(self, id: int | str) -> T:
        raise NotImplementedError


class RepositoryUpdateInterface[T](RepositoryInterface):
    @abstractmethod
    def update(self, id: int | str, update_data: dict) -> T:
        raise NotImplementedError


class RepositoryBaseInterface(RepositoryCreateInterface,
                              RepositoryGetInterface,
                              RepositoryUpdateInterface):
    pass
    # def __init__(self, session: AsyncSession) -> None:
    #     self.session = session

    # @abstractmethod
    # def create(self, create_data: dict) -> T:
    #     raise NotImplementedError

    # @abstractmethod
    # def get(self, id: int | str) -> T:
    #     raise NotImplementedError

    # @abstractmethod
    # def update(self, id: int | str, update_data: dict) -> T:
    #     raise NotImplementedError


class BaseRepository(RepositoryCreateInterface):
    @override
    def __init__(self, session: AsyncSession, model: type[Base]) -> None:
        super().__init__(session)
        self.model = model

    @override
    async def create(self, create_data: dict) -> Base:
        entry = self.model(**create_data)

        self.session.add(entry)
        await self._refresh(entry)

        return entry


class CustomerInfoRepository(RepositoryBaseInterface):
    @override
    async def create(self, create_data: dict[str, str]) -> CustomerInfo:
        customer_info = CustomerInfo(**create_data)

        self.session.add(customer_info)
        await self._refresh(customer_info)

        return customer_info

    @override
    async def get(self, id: str) -> CustomerInfo | None:
        stmt = select(CustomerInfo).where(CustomerInfo.customer_id == id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    @override
    async def update(self, id: str, update_data: dict[str, str]) -> CustomerInfo:
        customer_info = await self.get(id)

        for field, value in update_data.items():
            if (value is not None) and (hasattr(customer_info, field)):
                setattr(customer_info, field, value)
        await self._refresh(customer_info)

        return customer_info

    # async def _refresh(self, customer_info: CustomerInfo) -> None:
    #     await self.session.commit()
    #     await self.session.refresh(customer_info)
