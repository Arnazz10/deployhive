from kubernetes import client, config
from config import settings
import os

class K8sDeployer:
    def __init__(self):
        if settings.KUBE_CONFIG_PATH and os.path.exists(settings.KUBE_CONFIG_PATH):
            config.load_kube_config(config_file=settings.KUBE_CONFIG_PATH)
        else:
            try:
                config.load_incluster_config()
            except config.ConfigException:
                config.load_kube_config() # Fallback to default ~/.kube/config

        self.apps_v1 = client.AppsV1Api()
        self.core_v1 = client.CoreV1Api()

    def deploy(self, deployment_id: str, image_url: str):
        namespace = "default"
        name = f"app-{deployment_id}"
        
        # Deployment
        container = client.V1Container(
            name=name,
            image=image_url,
            ports=[client.V1ContainerPort(container_port=80)]
        )
        template = client.V1PodTemplateSpec(
            metadata=client.V1ObjectMeta(labels={"app": name}),
            spec=client.V1PodSpec(containers=[container])
        )
        spec = client.V1DeploymentSpec(
            replicas=1,
            template=template,
            selector=client.V1LabelSelector(match_labels={"app": name})
        )
        deployment = client.V1Deployment(
            api_version="apps/v1",
            kind="Deployment",
            metadata=client.V1ObjectMeta(name=name),
            spec=spec
        )

        try:
            self.apps_v1.create_namespaced_deployment(namespace=namespace, body=deployment)
        except client.exceptions.ApiException as e:
            if e.status == 409: # Already exists
                self.apps_v1.replace_namespaced_deployment(name=name, namespace=namespace, body=deployment)
            else:
                raise

        # Service
        service = client.V1Service(
            api_version="v1",
            kind="Service",
            metadata=client.V1ObjectMeta(name=name),
            spec=client.V1ServiceSpec(
                selector={"app": name},
                ports=[client.V1ServicePort(port=80, target_port=80)],
                type="LoadBalancer"
            )
        )

        try:
            self.core_v1.create_namespaced_service(namespace=namespace, body=service)
        except client.exceptions.ApiException as e:
            if e.status == 409:
                self.core_v1.replace_namespaced_service(name=name, namespace=namespace, body=service)
            else:
                raise

        # Construct endpoint (usually wait for LB or use subdomain logic)
        endpoint = f"http://{deployment_id}.{settings.APP_DOMAIN}"
        return endpoint

deployer = K8sDeployer()
