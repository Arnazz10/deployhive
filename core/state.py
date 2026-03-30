import json
import os
from models.deployment import DeploymentState, DeploymentList
from config import settings
from typing import Dict, List, Optional
from datetime import datetime

class StateManager:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.state: Dict[str, DeploymentState] = {}
        self.load()

    def load(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r') as f:
                data = json.load(f)
                self.state = {id: DeploymentState(**s) for id, s in data.items()}

    def save(self):
        with open(self.file_path, 'w') as f:
            json.dump({id: s.model_dump(mode='json') for id, s in self.state.items()}, f, indent=2)

    def update_deployment(self, deployment_id: str, **kwargs):
        if deployment_id in self.state:
            for k, v in kwargs.items():
                setattr(self.state[deployment_id], k, v)
            self.state[deployment_id].updated_at = datetime.utcnow()
            self.save()

    def add_deployment(self, deployment: DeploymentState):
        self.state[deployment.id] = deployment
        self.save()

    def get_all(self) -> List[DeploymentState]:
        return list(self.state.values())

    def get_by_id(self, deployment_id: str) -> Optional[DeploymentState]:
        return self.state.get(deployment_id)

state_manager = StateManager(settings.STATE_FILE_PATH)
