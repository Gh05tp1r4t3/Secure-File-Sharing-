from datetime import datetime
from . import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='viewer')
    totp_secret = db.Column(db.String(32), nullable=True)
    public_key = db.Column(db.Text, nullable=True)

    files = db.relationship('File', backref='owner', lazy=True)


class File(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(256), nullable=False)
    storage_path = db.Column(db.String(512), nullable=False)
    sha256 = db.Column(db.String(64), nullable=True)
    # HMAC-SHA256 signature of the file contents using server secret
    signature = db.Column(db.String(128), nullable=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Encryption metadata: IV (initialization vector) used for AES-GCM encryption
    iv = db.Column(db.Text, nullable=True)
    # Owner's wrapped AES key (wrapped with owner's public key) - used for re-sharing
    wrapped_key = db.Column(db.Text, nullable=True)
    # shares relationship populated by FileShare entries
    shares = db.relationship('FileShare', backref='file', lazy=True)


class Audit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True)
    action = db.Column(db.String(64), nullable=False)
    details = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


class FileShare(db.Model):
    """Represents a sharing of a file to a recipient with a wrapped AES key

    The `wrapped_key` field stores the AES key wrapped with the recipient's
    public RSA key (base64 or raw bytes stored as text). When a recipient
    downloads the file, the frontend can request the wrapped_key to unwrap
    and decrypt the file locally.
    """
    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.Integer, db.ForeignKey('file.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    wrapped_key = db.Column(db.Text, nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    recipient = db.relationship('User', backref='received_shares', lazy=True)
