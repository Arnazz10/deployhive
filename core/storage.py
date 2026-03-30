import boto3
from config import settings

class S3Storage:
    def __init__(self):
        self.s3 = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket = settings.S3_BUCKET_NAME

    def upload_log(self, deployment_id: str, log_content: str) -> str:
        key = f"logs/{deployment_id}.log"
        self.s3.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=log_content,
            ContentType='text/plain'
        )
        # Assuming public read or pre-signed URL logic could go here
        # For simplicity, returning a simulated URL
        return f"https://{self.bucket}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"

storage = S3Storage()
