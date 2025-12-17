from fastapi import FastAPI, Depends

from models import CustomerCreate, CustomerRead, CustomerUpdate
from services import Auth
from data.sql_models import Customer

app = FastAPI()

fastapi_users = Auth().fastapi_users

app.include_router(fastapi_users.get_auth_router(Auth().auth_backend),
                   prefix="/auth/jwt",
                   tags=["auth"])

app.include_router(fastapi_users.get_register_router(CustomerRead,
                                                     CustomerCreate),
                   prefix="/auth",
                   tags=["auth"])

app.include_router(fastapi_users.get_register_router(CustomerRead,
                                                     CustomerCreate),
                   prefix="/auth",
                   tags=["auth"])

app.include_router(fastapi_users.get_reset_password_router(),
                   prefix="/auth",
                   tags=["auth"])

app.include_router(fastapi_users.get_users_router(CustomerRead,
                                                  CustomerUpdate),
                   prefix="/users",
                   tags=["users"])


@app.get("/")
async def main() -> dict[str, str]:
    return {"test": "test"}


@app.get("/authenticated-route")
async def authenticated_route(customer: Customer = Depends(Auth().current_active_user)):
    return {"message": f"Hello {customer.email}"}
