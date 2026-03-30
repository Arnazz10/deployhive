from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class DeploymentState(BaseModel):
    id: str
    repo_url: str
    commit_sha: str
    status: str  # pending, building, deploying, success, failed
    image_url: Optional[str] = None
    endpoint_url: Optional[str] = None
    logs_url: Optional[str] = None
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

class DeploymentList(BaseModel):
    deployments: List[DeploymentState]
