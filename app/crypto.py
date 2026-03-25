import hashlib
import os
from flask import current_app
import hmac


def sha256_of_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()


def save_uploaded_file(storage_filename: str, uploaded_file) -> str:
    upload_folder = current_app.config.get('UPLOAD_FOLDER')
    path = os.path.join(upload_folder, storage_filename)
    uploaded_file.save(path)
    return path


def hmac_of_file(path: str, key: bytes) -> str:
    """Compute HMAC-SHA256 of file contents using the provided key (bytes).

    Returns hex digest string.
    """
    h = hmac.new(key, digestmod=hashlib.sha256)
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()
