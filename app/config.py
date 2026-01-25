from pydantic import PostgresDsn
from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class SlackEmojiConfig(BaseSettings):
    no_permission: str = "rac_believes_in_theory_about_green_lizards_and_space_lasers"
    no_file: str = "rac_yap"
    success: str = "rac_thumbs"
    lookup_error: str = "rac_pf"
    error: str = "rac_sobbing"
    

class SlackConfig(BaseSettings):
    bot_token: str
    signing_secret: str
    maintainer_id: str
    app_token: str | None = None
    heartbeat_channel: str | None = None
    whitelisted_users: list[str] = ["U054VC2KM9P"]
    emojis: SlackEmojiConfig = SlackEmojiConfig()


class S3Config(BaseSettings):
    access_key: str
    secret_key: str
    bucket_name: str
    base_url: str
    region: str


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_nested_delimiter="__", extra="ignore"
    )
    slack: SlackConfig
    s3: S3Config
    database_url: PostgresDsn
    environment: str = "development"
    base_url: str
    timezone: str = "Europe/London"
    port: int = 3000


config = Config()  # type: ignore
