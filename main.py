from fastapi import FastAPI

import api
from models import CustomerCreate, CustomerRead, CustomerUpdate
from services import Auth

app = FastAPI()

fastapi_users = Auth().fastapi_users

app.include_router(fastapi_users.get_auth_router(Auth().auth_backend),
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
                   tags=["users"])

app.include_router(api.router)
