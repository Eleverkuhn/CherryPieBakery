import uuid

from fastapi_users import schemas


class CustomerCreate(schemas.BaseUserCreate):
    pass


class CustomerRead(schemas.BaseUser[uuid.UUID]):
    pass


class CustomerUpdate(schemas.BaseUserUpdate):
    pass
