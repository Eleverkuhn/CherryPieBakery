import uuid

from pydantic import BaseModel, Field
from fastapi_users import schemas

from data.sql_models import FieldLen


class CustomerCreate(schemas.BaseUserCreate):
    pass


class CustomerRead(schemas.BaseUser[uuid.UUID]):
    pass


class CustomerUpdate(schemas.BaseUserUpdate):
    pass


class CustomerInfo(BaseModel):
    phone: str = Field(min_length=FieldLen.phone, max_length=FieldLen.phone)
    first_name: str = Field(min_length=FieldLen.min_name,
                            max_length=FieldLen.max_name)
    middle_name: str = Field(min_length=FieldLen.min_name,
                             max_length=FieldLen.max_name)
    last_name: str = Field(min_length=FieldLen.min_name,
                           max_length=FieldLen.max_name)


class CustomerInfoUpdate(BaseModel):
    phone: str | None = Field(None,
                              min_length=FieldLen.phone,
                              max_length=FieldLen.phone)

    first_name: str | None = Field(None,
                                   min_length=FieldLen.min_name,
                                   max_length=FieldLen.max_name)

    middle_name: str | None = Field(None,
                                    min_length=FieldLen.min_name,
                                    max_length=FieldLen.max_name)

    last_name: str | None = Field(None,
                                  min_length=FieldLen.min_name,
                                  max_length=FieldLen.max_name)
