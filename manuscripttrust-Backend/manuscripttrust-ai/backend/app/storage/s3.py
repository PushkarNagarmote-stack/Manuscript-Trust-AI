"""MinIO / S3-compatible object storage service (TICKET-006/007).

Provides bucket creation, upload, download, delete, and signed URL
utilities backed by boto3.
"""

from __future__ import annotations

import uuid
from typing import Optional

import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import settings
from app.core.exceptions import StorageError
from app.utils.logging import get_logger

logger = get_logger(__name__)


class StorageService:
    """S3-compatible storage abstraction over MinIO."""

    def __init__(self) -> None:
        """Initialize the S3 client."""
        self.endpoint = settings.MINIO_ENDPOINT
        self.access_key = settings.MINIO_ACCESS_KEY
        self.secret_key = settings.MINIO_SECRET_KEY
        self.bucket = settings.MINIO_BUCKET
        self.secure = settings.MINIO_SECURE
        self.region = settings.MINIO_REGION
        self._client: Optional[object] = None

    @property
    def client(self) -> object:
        """Lazily create and cache the boto3 S3 client."""
        if self._client is None:
            self._client = boto3.client(
                "s3",
                endpoint_url=(
                    f"{'https' if self.secure else 'http'}://{self.endpoint}"
                ),
                aws_access_key_id=self.access_key,
                aws_secret_access_key=self.secret_key,
                region_name=self.region,
                config=Config(signature_version="s3v4"),
            )
        return self._client

    def ensure_bucket(self) -> None:
        """Create the bucket if it does not exist and apply a policy.

        Raises:
            StorageError: If bucket creation fails.
        """
        try:
            buckets = self.client.list_buckets().get("Buckets", [])
            exists = any(b["Name"] == self.bucket for b in buckets)
            if not exists:
                self.client.create_bucket(Bucket=self.bucket)
                logger.info("Created bucket: {}", self.bucket)
            # Apply a private-by-default policy (block public access).
            self._apply_bucket_policy()
        except (BotoCoreError, ClientError) as exc:
            logger.error("Bucket setup failed: {}", exc)
            raise StorageError("Failed to initialize storage bucket") from exc

    def _apply_bucket_policy(self) -> None:
        """Apply a restrictive bucket policy (no public access)."""
        policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Sid": "DenyPublicRead",
                    "Effect": "Deny",
                    "Principal": "*",
                    "Action": ["s3:GetObject"],
                    "Resource": [f"arn:aws:s3:::{self.bucket}/*"],
                    "Condition": {"Bool": {"aws:SecureTransport": "false"}},
                }
            ],
        }
        try:
            self.client.put_bucket_policy(
                Bucket=self.bucket, Policy=__import__("json").dumps(policy)
            )
        except (BotoCoreError, ClientError) as exc:  # pragma: no cover
            logger.warning("Could not apply bucket policy: {}", exc)

    def build_object_key(
        self, project_id: uuid.UUID, document_id: uuid.UUID, safe_filename: str
    ) -> str:
        """Build a structured object key for storage.

        Args:
            project_id: The project UUID.
            document_id: The document version UUID.
            safe_filename: The sanitized filename.

        Returns:
            The object key.
        """
        return f"projects/{project_id}/documents/{document_id}/{safe_filename}"

    def upload_bytes(
        self,
        object_key: str,
        data: bytes,
        content_type: str,
        *,
        metadata: Optional[dict] = None,
    ) -> None:
        """Upload raw bytes to the object store.

        Args:
            object_key: The object key.
            data: The file bytes.
            content_type: The MIME type.
            metadata: Optional user metadata.

        Raises:
            StorageError: If the upload fails.
        """
        try:
            self.client.put_object(
                Bucket=self.bucket,
                Key=object_key,
                Body=data,
                ContentType=content_type,
                Metadata=metadata or {},
            )
        except (BotoCoreError, ClientError) as exc:
            logger.error("Upload failed for {}: {}", object_key, exc)
            raise StorageError("Failed to upload file") from exc

    def upload_file(
        self,
        object_key: str,
        file_path: str,
        content_type: str,
        *,
        metadata: Optional[dict] = None,
    ) -> None:
        """Upload a file from disk.

        Args:
            object_key: The object key.
            file_path: Local file path.
            content_type: The MIME type.
            metadata: Optional user metadata.

        Raises:
            StorageError: If the upload fails.
        """
        try:
            self.client.upload_file(
                file_path,
                self.bucket,
                object_key,
                ExtraArgs={"ContentType": content_type, "Metadata": metadata or {}},
            )
        except (BotoCoreError, ClientError) as exc:
            logger.error("Upload failed for {}: {}", object_key, exc)
            raise StorageError("Failed to upload file") from exc

    def download_bytes(self, object_key: str) -> bytes:
        """Download an object's bytes.

        Args:
            object_key: The object key.

        Returns:
            The object's raw bytes.

        Raises:
            StorageError: If the download fails.
        """
        try:
            response = self.client.get_object(Bucket=self.bucket, Key=object_key)
            return response["Body"].read()
        except (BotoCoreError, ClientError) as exc:
            logger.error("Download failed for {}: {}", object_key, exc)
            raise StorageError("Failed to download file") from exc

    def download_to_file(self, object_key: str, file_path: str) -> None:
        """Download an object to a local file.

        Args:
            object_key: The object key.
            file_path: Local destination path.

        Raises:
            StorageError: If the download fails.
        """
        try:
            self.client.download_file(self.bucket, object_key, file_path)
        except (BotoCoreError, ClientError) as exc:
            logger.error("Download failed for {}: {}", object_key, exc)
            raise StorageError("Failed to download file") from exc

    def delete_object(self, object_key: str) -> None:
        """Delete an object from the store.

        Args:
            object_key: The object key.

        Raises:
            StorageError: If the delete fails.
        """
        try:
            self.client.delete_object(Bucket=self.bucket, Key=object_key)
        except (BotoCoreError, ClientError) as exc:
            logger.error("Delete failed for {}: {}", object_key, exc)
            raise StorageError("Failed to delete file") from exc

    def object_exists(self, object_key: str) -> bool:
        """Check whether an object exists.

        Args:
            object_key: The object key.

        Returns:
            True if the object exists.
        """
        try:
            self.client.head_object(Bucket=self.bucket, Key=object_key)
            return True
        except ClientError:
            return False

    def generate_signed_url(self, object_key: str, expires_in: int = 3600) -> str:
        """Generate a pre-signed URL for temporary access.

        Args:
            object_key: The object key.
            expires_in: Expiry in seconds.

        Returns:
            The pre-signed URL.

        Raises:
            StorageError: If URL generation fails.
        """
        try:
            return self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": object_key},
                ExpiresIn=expires_in,
            )
        except (BotoCoreError, ClientError) as exc:
            logger.error("Signed URL generation failed for {}: {}", object_key, exc)
            raise StorageError("Failed to generate signed URL") from exc


# Singleton instance
storage_service = StorageService()


def get_storage_service() -> StorageService:
    """Return the shared storage service instance."""
    return storage_service
