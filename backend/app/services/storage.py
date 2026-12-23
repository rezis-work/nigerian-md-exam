"""
Fly.io Tigris S3-compatible object storage helper for durable storage of
student-uploaded medical PDFs & lecture notes. Gracefully no-ops when
BUCKET_NAME / AWS_ENDPOINT_URL_S3 are not configured (e.g., local dev).
"""
import logging
from typing import Optional

from app.config import get_settings

logger = logging.getLogger(__name__)


class TigrisStorageService:
    def __init__(self) -> None:
        self._client = None

    @property
    def is_configured(self) -> bool:
        s = get_settings()
        return bool(s.bucket_name and s.aws_endpoint_url_s3 and s.aws_access_key_id and s.aws_secret_access_key)

    def _get_client(self):
        if self._client is None and self.is_configured:
            import boto3

            s = get_settings()
            self._client = boto3.client(
                "s3",
                endpoint_url=s.aws_endpoint_url_s3,
                aws_access_key_id=s.aws_access_key_id,
                aws_secret_access_key=s.aws_secret_access_key,
                region_name=s.aws_region or "auto",
            )
        return self._client

    def upload_document(self, owner_id: str, doc_id: str, filename: str, data: bytes) -> Optional[str]:
        if not self.is_configured:
            return None
        s = get_settings()
        key = f"uploads/{owner_id}/{doc_id}/{filename}"
        try:
            self._get_client().put_object(Bucket=s.bucket_name, Key=key, Body=data)
            return key
        except Exception as exc:
            logger.warning("Tigris upload failed for %s: %s", key, exc)
            return None

    def delete_document(self, owner_id: str, doc_id: str, filename: str) -> None:
        if not self.is_configured:
            return
        s = get_settings()
        key = f"uploads/{owner_id}/{doc_id}/{filename}"
        try:
            self._get_client().delete_object(Bucket=s.bucket_name, Key=key)
        except Exception as exc:
            logger.warning("Tigris delete failed for %s: %s", key, exc)

    def status(self) -> str:
        if not self.is_configured:
            return "not_configured"
        try:
            s = get_settings()
            self._get_client().head_bucket(Bucket=s.bucket_name)
            return "connected"
        except Exception:
            return "configured"


tigris_storage = TigrisStorageService()
