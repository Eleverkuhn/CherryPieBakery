import os
import sys
from pathlib import Path

from loguru import logger
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent.parent.parent


class Env(BaseSettings):
    test_env: str

    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str
    postgres_port: str

    postgres_test_db: str
    postgres_test_port: str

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


class Logger:
    dir = BASE_DIR.joinpath("logs")
    format = "[{level}] ({time:YYYY-MM-DD hh:mm:ss A}): {message} at {module}.{function}, line {line}"

    def __init__(self, level: str = "INFO") -> None:
        self.logger = logger
        self.level = level

    def get(self):
        if self.level == "INFO":
            self._set_info_level()
        elif self.level == "WARNING":
            self._set_warning_level()
        elif self.level == "DEBUG":
            self._set_debug_level()
        return self.logger

    def _set_info_level(self) -> None:
        self.logger.add(self.dir.joinpath("info.log"),
                        format=self.format,
                        level="INFO",
                        filter=lambda record: record["level"].name == "INFO")

    def _set_warning_level(self) -> None:
        self.logger.add(self.dir.joinpath("warnings.log"),
                        format=self.format,
                        level="WARNING")

    def _set_debug_level(self) -> None:
        self.logger.add(sys.stderr, format=self.format, level="DEBUG")


def load_env() -> Env:
    if os.getenv("TEST_ENV") == "docker":
        env_file = BASE_DIR / ".env"
    else:
        env_file = BASE_DIR / ".env.local"
    return Env(_env_file=str(env_file))
