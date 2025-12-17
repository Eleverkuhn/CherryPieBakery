import os

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent.parent.parent


class Env(BaseSettings):
    test_env: str

    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str
    postgres_port: str

    redis_password: str
    redis_host: str
    redis_port: str

    kafka_port: str
    kafka_kraft_mode: str
    kafka_process_roles: str
    kafka_node_id: str
    kafka_listeners: str
    kafka_controller_listener_names: str
    kafka_advertised_listeners: str
    kafka_controller_quorum_voters: str

    nginx_port: str

    fastapi_host: str
    fastapi_port: str

    pythonpath: str

    secret: str

    model_config = SettingsConfigDict(env_file=None)


def load_env() -> Env:
    if os.getenv("TEST_ENV") == "docker":
        env_file = BASE_DIR / ".env"
    else:
        env_file = BASE_DIR / ".env.local"
    return Env(_env_file=str(env_file))
