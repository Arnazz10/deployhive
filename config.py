from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    # AWS Config
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str

    # GitHub Config
    GITHUB_WEBHOOK_SECRET: str

    # Docker Config
    DOCKER_REGISTRY: str  # e.g., "docker.io/username" or "aws_account_id.dkr.ecr.region.amazonaws.com"
    DOCKER_USERNAME: Optional[str] = None
    DOCKER_PASSWORD: Optional[str] = None

    # Kubernetes Config
    KUBE_CONFIG_PATH: Optional[str] = None  # If None, it will try in-cluster config

    # App Config
    APP_DOMAIN: str = "deployhive.local"
    STATE_FILE_PATH: str = "state.json"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
