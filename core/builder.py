import docker
import git
import os
import shutil
import time
from config import settings
from core.metrics import BUILD_DURATION_SECONDS

class ImageBuilder:
    def __init__(self):
        self.client = docker.from_env()
        if settings.DOCKER_USERNAME and settings.DOCKER_PASSWORD:
            self.client.login(
                username=settings.DOCKER_USERNAME,
                password=settings.DOCKER_PASSWORD,
                registry=settings.DOCKER_REGISTRY.split('/')[0] if '/' in settings.DOCKER_REGISTRY else None
            )

    def build_and_push(self, repo_url: str, commit_sha: str, deployment_id: str):
        start_time = time.time()
        build_dir = f"/tmp/build_{deployment_id}"
        image_tag = f"{settings.DOCKER_REGISTRY}/deployhive-{deployment_id}:latest"
        
        logs = []
        try:
            # Clone
            logs.append(f"Cloning {repo_url}...")
            repo = git.Repo.clone_from(repo_url, build_dir)
            repo.git.checkout(commit_sha)

            # Build
            logs.append(f"Building image {image_tag}...")
            image, build_logs = self.client.images.build(
                path=build_dir,
                tag=image_tag,
                rm=True
            )
            for line in build_logs:
                if 'stream' in line:
                    logs.append(line['stream'].strip())

            # Push
            logs.append(f"Pushing image {image_tag}...")
            for line in self.client.images.push(image_tag, stream=True, decode=True):
                if 'status' in line:
                    logs.append(line['status'])
                if 'error' in line:
                    raise Exception(line['error'])

            logs.append("Build and push successful.")
            return image_tag, "\n".join(logs)
        except Exception as e:
            logs.append(f"Build failed: {str(e)}")
            raise Exception("\n".join(logs))
        finally:
            if os.path.exists(build_dir):
                shutil.rmtree(build_dir)
            BUILD_DURATION_SECONDS.labels(repo=repo_url).observe(time.time() - start_time)

builder = ImageBuilder()
