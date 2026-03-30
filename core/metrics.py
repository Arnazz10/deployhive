from prometheus_client import Counter, Histogram

DEPLOYMENTS_TOTAL = Counter(
    "deployments_total", "Total number of deployments triggered", ["repo", "status"]
)

DEPLOYMENTS_FAILED_TOTAL = Counter(
    "deployments_failed_total", "Total number of failed deployments", ["repo", "reason"]
)

BUILD_DURATION_SECONDS = Histogram(
    "build_duration_seconds", "Time taken for the build process", ["repo"]
)
