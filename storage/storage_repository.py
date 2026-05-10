# storage/storage_repository.py
from typing import Optional
from google.cloud.storage import Bucket


class StorageRepository:
    """
    Thin wrapper around Firebase Storage (GCS).
    Keeps all storage operations clean and isolated.
    """

    def __init__(self, bucket: Bucket):
        self.bucket = bucket

    # ---------- Upload ----------
    def upload_file(self, path: str, local_path: str):
        """
        Uploads a local file to the given storage path.
        """
        blob = self.bucket.blob(path)
        blob.upload_from_filename(local_path)

    def upload_bytes(self, path: str, data: bytes, content_type: Optional[str] = None):
        """
        Uploads raw bytes (useful for generated overlays).
        """
        blob = self.bucket.blob(path)
        blob.upload_from_string(data, content_type=content_type)

    # ---------- Download ----------
    def download_file(self, path: str, local_path: str):
        blob = self.bucket.blob(path)
        blob.download_to_filename(local_path)

    def download_bytes(self, path: str) -> bytes:
        blob = self.bucket.blob(path)
        return blob.download_as_bytes()

    # ---------- Delete ----------
    def delete(self, path: str):
        self.bucket.blob(path).delete()

    # ---------- Metadata ----------
    def exists(self, path: str) -> bool:
        return self.bucket.blob(path).exists()

    def get_url(self, path: str) -> str:
        """
        Returns a public URL (works in emulator or if object is public).
        """
        return self.bucket.blob(path).public_url
