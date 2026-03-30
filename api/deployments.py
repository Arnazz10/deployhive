from fastapi import APIRouter, HTTPException
from core.state import state_manager
from models.deployment import DeploymentState, DeploymentList

router = APIRouter(prefix="/deployments", tags=["deployments"])

@router.get("/", response_model=DeploymentList)
async def list_deployments():
    return DeploymentList(deployments=state_manager.get_all())

@router.get("/{id}", response_model=DeploymentState)
async def get_deployment(id: str):
    deployment = state_manager.get_by_id(id)
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")
    return deployment
