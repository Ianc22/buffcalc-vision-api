# db/repositories/storage_repository.py

from io import BytesIO
import os
import tempfile
from PIL import Image
import time
from google.cloud import exceptions
from google.cloud.storage import Blob, Client as StorageClient
# from io import BytesIO

class StorageRepository:
    def __init__(self, storage: StorageClient, bucket_name):
        self.storage = storage
        self.bucket = storage.bucket(bucket_name)

    def upload(self, run_id, sample_id, local_path, kind, ext):
        blob_path = f"{run_id}/{sample_id}/{kind}.{ext}"
        blob = self.bucket.blob(blob_path)
        blob.upload_from_filename(local_path)
        return blob.public_url

    def upload_image(self, run_id, sample_id, local_path, kind):
        return self.upload(run_id, sample_id, local_path, kind, "png")

    def upload_text(self, run_id, sample_id, local_path, kind):
        return self.upload(run_id, sample_id, local_path, kind, "txt")

    def upload_pil_image(self, run_id, sample_id, pil_img, kind):
        fd, tmp_path = tempfile.mkstemp(suffix=".png")
        os.close(fd)  # close the handle so PIL can write

        pil_img.save(tmp_path, format="PNG")
        try:
            return self.upload_image(run_id, sample_id, tmp_path, kind)
        finally:
            os.remove(tmp_path)


    # ⭐ FIXED
    def download_image(self, run_id, sample_id, kind, return_blob=False):
        blob_path = f"{run_id}/{sample_id}/{kind}.png"
        return self.download_with_retry(blob_path, return_blob=return_blob)
    
    def download_to_pil(self, storage_path: str) -> Image.Image:
        """Downloads a blob directly into a PIL Image in memory."""
        return self.download_with_retry(storage_path)

    
    def download_with_retry(self, storage_path: str, return_blob=False, retries=3, delay=1):
        for i in range(retries):
            try:
                blob = self.bucket.blob(storage_path)
                
                if return_blob:
                    # reload() will throw NotFound if the file doesn't exist
                    blob.reload() 
                    return blob
                
                img_bytes = blob.download_as_bytes()
                return Image.open(BytesIO(img_bytes))
                
            except exceptions.NotFound:
                if i < retries - 1:
                    time.sleep(delay)
                    continue
                # If we've exhausted retries, return None instead of crashing
                return None  # Final attempt failed

    def delete_run_folder(self, prefix: str, run_id: str):
        """Deletes all files associated with a specific run_id."""
        folder_path = f"{prefix}/{run_id}/"
        
        # list_blobs returns an iterator for all files in that 'folder'
        blobs = self.bucket.list_blobs(prefix=folder_path)
        
        # Delete them in a batch (most efficient)
        with self.storage.batch():
            for blob in blobs:
                blob.delete()
        
        print(f"Deleted all storage assets for run: {run_id}")



    # def upload_pil_image(self, prefix, run_id, sample_id, pil_img, kind):
    #     """
    #     Uploads a PIL image directly from memory as PNG.
    #     """
    #     buffer = BytesIO()
    #     pil_img.save(buffer, format="PNG")
    #     buffer.seek(0)

    #     blob_path = f"{prefix}/{run_id}/{sample_id}/{kind}.png"
    #     blob = self.bucket.blob(blob_path)
    #     blob.upload_from_file(buffer, content_type="image/png")

    #     return blob.public_url

