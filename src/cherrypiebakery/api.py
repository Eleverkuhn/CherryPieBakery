from fastapi import APIRouter, Depends, status
from fastapi_utils.cbv import cbv
from sqlalchemy.ext.asyncio import AsyncSession

from models import CustomerInfo, CustomerInfoUpdate
from services import Auth, CustomerInfoService
from data.db_connection import get_async_session
from data.sql_models import Customer

router = APIRouter()


@cbv(router)
class CustomerInfoEndpoint:
    session: AsyncSession = Depends(get_async_session)
    user: Customer = Depends(Auth().current_active_user)

    @property
    def service(self) -> CustomerInfoService:
        return CustomerInfoService(self.session, self.user)

    @router.get("/my/info",
                response_model=CustomerInfo,
                status_code=status.HTTP_200_OK)
    async def get_customer_info(self) -> CustomerInfo:
        customer_info = await self.service.get_customer_info()
        return customer_info

    @router.post("/my/info",
                 response_model=CustomerInfo,
                 status_code=status.HTTP_201_CREATED)
    async def create_customer_info(self, customer_info: CustomerInfo) -> CustomerInfo:
        customer_info = await self.service.create_customer_info(customer_info)
        return customer_info

    @router.patch("/my/info",
                  response_model=CustomerInfo,
                  status_code=status.HTTP_200_OK)
    async def update_customer_info(self,
                                   customer_info: CustomerInfoUpdate):
        customer_info = await self.service.update_customer_info(customer_info)
        return customer_info
