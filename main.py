from fastapi import FastAPI, Request, BackgroundTasks, Header, HTTPException
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app
import uuid
import logging

from config import settings
from api import deployments
from utils.crypto import verify_github_signature
from models.deployment import DeploymentState
from core.state import state_manager
from core.builder import builder
from core.deployer import deployer
from core.storage import storage
from core.metrics import DEPLOYMENTS_TOTAL, DEPLOYMENTS_FAILED_TOTAL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="DeployHive PaaS")

# Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

app.include_router(deployments.router)

async def run_pipeline(deployment_id: str, repo_url: str, commit_sha: str):
    try:
        state_manager.update_deployment(deployment_id, status="building")
        image_url, build_logs = builder.build_and_push(repo_url, commit_sha, deployment_id)
        
        # Upload logs
        logs_url = storage.upload_log(deployment_id, build_logs)
        state_manager.update_deployment(deployment_id, logs_url=logs_url, image_url=image_url)

        # Deploy
        state_manager.update_deployment(deployment_id, status="deploying")
        endpoint_url = deployer.deploy(deployment_id, image_url)
        
        state_manager.update_deployment(deployment_id, status="success", endpoint_url=endpoint_url)
        DEPLOYMENTS_TOTAL.labels(repo=repo_url, status="success").inc()
    except Exception as e:
        logger.error(f"Pipeline failed for {deployment_id}: {str(e)}")
        state_manager.update_deployment(deployment_id, status="failed")
        # Try to upload partial logs if available
        try:
            storage.upload_log(deployment_id, str(e))
        except:
            pass
        DEPLOYMENTS_FAILED_TOTAL.labels(repo=repo_url, reason=str(e)[:50]).inc()
        DEPLOYMENTS_TOTAL.labels(repo=repo_url, status="failed").inc()

@app.post("/webhook")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_hub_signature_256: str = Header(None)
):
    body = await request.body()
    if not verify_github_signature(body, settings.GITHUB_WEBHOOK_SECRET, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid signature")

    payload = await request.json()
    if "push" in request.headers.get("X-GitHub-Event", "") or "push" == request.headers.get("X-GitHub-Event", ""): # Simplified check
        repo_url = payload["repository"]["clone_url"]
        commit_sha = payload["after"]
        
        deployment_id = str(uuid.uuid4())[:8]
        deployment = DeploymentState(
            id=deployment_id,
            repo_url=repo_url,
            commit_sha=commit_sha,
            status="pending"
        )
        state_manager.add_deployment(deployment)
        
        background_tasks.add_task(run_pipeline, deployment_id, repo_url, commit_sha)
        
        return {"status": "triggered", "deployment_id": deployment_id}
    
    return {"status": "ignored"}

@app.get("/")
async def root():
    return {"name": "DeployHive", "version": "0.1.0"}
