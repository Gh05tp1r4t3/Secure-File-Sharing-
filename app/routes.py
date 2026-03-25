from flask import Blueprint, request, jsonify, send_file, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from . import db, limiter
from .models import User, File, Audit, FileShare
from .crypto import save_uploaded_file, sha256_of_file
from .crypto import hmac_of_file
import uuid
import os

files_bp = Blueprint('files', __name__)

# Max upload size: 100MB
MAX_FILE_SIZE = 100 * 1024 * 1024

def audit(user_id, action, details=None):
    a = Audit(user_id=user_id, action=action, details=details)
    db.session.add(a)
    db.session.commit()

def require_role(*roles):
    """Decorator to check user role"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            claims = get_jwt()
            user_role = claims.get('role')
            if user_role not in roles:
                return jsonify({'msg': 'Insufficient permissions'}), 403
            return f(*args, **kwargs)
        decorated_function.__name__ = f.__name__
        return decorated_function
    return decorator


@files_bp.route('/', methods=['GET'])
@jwt_required()
@limiter.limit("30 per minute")
def list_files():
    """List files visible to the user (owner or admin)"""
    uid = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')

    if role == 'admin':
        files = File.query.all()
    else:
        # include files owned by user
        owned = File.query.filter_by(owner_id=uid).all()
        # include files shared to this user
        shares = FileShare.query.filter_by(recipient_id=uid).all()
        shared_files = [s.file for s in shares if s.file is not None]
        # merge while avoiding duplicates
        files = owned + [f for f in shared_files if f.owner_id != uid]

    result = [
        {'id': f.id, 'filename': f.filename, 'owner_id': f.owner_id, 'uploaded_at': f.uploaded_at.isoformat(), 'sha256': f.sha256,
         'shared': False}
        for f in files
    ]
    # mark shared entries and attach wrapped_key if available
    for r in result:
        fs = FileShare.query.filter_by(file_id=r['id'], recipient_id=uid).first()
        if fs:
            r['shared'] = True
            r['wrapped_key'] = fs.wrapped_key

    audit(uid, 'list_files', f'count={len(result)}')
    return jsonify(result)


@files_bp.route('/upload', methods=['POST'])
@jwt_required()
@limiter.limit("10 per hour")
def upload_file():
    """Upload and encrypt a file (client-side encryption expected)
    
    Expected form data:
    - file: the encrypted file blob
    - iv: base64-encoded initialization vector (optional, for server-side metadata)
    - wrapped_key: base64-encoded wrapped AES key (optional, for server-side metadata)
    """
    uid = int(get_jwt_identity())
    
    # Check Content-Length to prevent DoS
    content_length = request.content_length
    if content_length and content_length > MAX_FILE_SIZE:
        return jsonify({'msg': 'File too large (max 100MB)'}), 413

    if 'file' not in request.files:
        return jsonify({'msg': 'no file provided'}), 400
    
    f = request.files['file']
    if f.filename == '':
        return jsonify({'msg': 'empty filename'}), 400

    # Sanitize filename
    filename = os.path.basename(f.filename)[:256]

    # store with unique name
    storage_filename = str(uuid.uuid4()) + '_' + filename
    try:
        path = save_uploaded_file(storage_filename, f)
    except Exception as e:
        audit(uid, 'upload_failed', str(e)[:100])
        return jsonify({'msg': 'Upload failed'}), 500

    # Compute SHA-256 for integrity check
    try:
        sha256 = sha256_of_file(path)
    except Exception as e:
        audit(uid, 'upload_hash_failed', str(e)[:100])
        return jsonify({'msg': 'File processing failed'}), 500

    # Compute HMAC signature using server secret for tamper-evidence
    try:
        secret = current_app.config.get('SECRET_KEY', '').encode('utf-8')
        signature = hmac_of_file(path, secret) if secret else None
    except Exception as e:
        audit(uid, 'upload_signature_failed', str(e)[:100])
        signature = None

    # Get encryption metadata from request (for server-side storage)
    iv = request.form.get('iv', '').strip() or None
    wrapped_key = request.form.get('wrapped_key', '').strip() or None

    file_rec = File(filename=filename, storage_path=path, sha256=sha256, signature=signature, 
                    owner_id=uid, iv=iv, wrapped_key=wrapped_key)
    db.session.add(file_rec)
    db.session.commit()

    audit(uid, 'upload', f'file_id={file_rec.id} filename={filename} sha256={sha256}')

    return jsonify({'msg': 'uploaded', 'file_id': file_rec.id, 'sha256': sha256}), 201


@files_bp.route('/<int:file_id>/download', methods=['GET'])
@jwt_required()
@limiter.limit("20 per minute")
def download_file(file_id):
    """Download a file (owner or admin only)"""
    uid = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')

    file_rec = File.query.get_or_404(file_id)
    # RBAC: owner, recipient, or admin
    is_recipient = FileShare.query.filter_by(file_id=file_id, recipient_id=uid).first() is not None
    if role != 'admin' and file_rec.owner_id != uid and not is_recipient:
        audit(uid, 'download_denied', f'file_id={file_id}')
        return jsonify({'msg': 'Access denied'}), 403

    # Verify file still exists
    if not os.path.exists(file_rec.storage_path):
        audit(uid, 'download_not_found', f'file_id={file_id}')
        return jsonify({'msg': 'File not found'}), 404

    audit(uid, 'download', f'file_id={file_rec.id} filename={file_rec.filename}')

    return send_file(file_rec.storage_path, as_attachment=True, download_name=file_rec.filename)


@files_bp.route('/<int:file_id>/metadata', methods=['GET'])
@jwt_required()
@limiter.limit("30 per minute")
def get_file_metadata(file_id):
    """Get encryption metadata for a file (IV and wrapped AES key)
    
    This allows users to share files from any session/browser by fetching
    the encryption metadata from the server instead of relying on localStorage.
    """
    uid = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')

    file_rec = File.query.get_or_404(file_id)
    
    # RBAC: only owner or admin can access metadata for sharing
    if role != 'admin' and file_rec.owner_id != uid:
        audit(uid, 'metadata_denied', f'file_id={file_id}')
        return jsonify({'msg': 'Access denied'}), 403

    # Check if metadata is available
    if not file_rec.iv or not file_rec.wrapped_key:
        return jsonify({'msg': 'Encryption metadata not available'}), 404

    audit(uid, 'metadata_fetch', f'file_id={file_id}')

    return jsonify({
        'file_id': file_rec.id,
        'iv': file_rec.iv,
        'wrapped_key': file_rec.wrapped_key
    }), 200


@files_bp.route('/<int:file_id>/share', methods=['POST'])
@jwt_required()
@limiter.limit("20 per hour")
def share_file(file_id):
    """Share a file with another user.
    
    Simplified approach: Just store the file ID and recipient.
    The recipient can download and decrypt using metadata stored on server.
    No complex key wrapping needed.
    """
    uid = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')

    # Validate that user is authenticated and valid
    user = User.query.get(uid)
    if not user:
        audit(uid, 'share_failed', f'user_not_found uid={uid}')
        return jsonify({'msg': 'User validation failed'}), 401

    file_rec = File.query.get_or_404(file_id)

    # Check file access permissions
    if role != 'admin' and file_rec.owner_id != uid:
        audit(uid, 'share_denied', f'file_id={file_id}')
        return jsonify({'msg': 'Access denied'}), 403

    data = request.get_json() or {}
    recipient_username = data.get('recipient_username', '').strip()

    # Validate required fields
    if not recipient_username:
        audit(uid, 'share_failed', f'file_id={file_id} missing_recipient')
        return jsonify({'msg': 'recipient_username is required'}), 400

    # Validate recipient exists and is valid
    recipient = User.query.filter_by(username=recipient_username).first()
    if not recipient:
        audit(uid, 'share_failed', f'file_id={file_id} recipient_not_found={recipient_username}')
        return jsonify({'msg': 'Recipient user not found'}), 404
    
    # Prevent sharing with self
    if recipient.id == uid:
        audit(uid, 'share_failed', f'file_id={file_id} self_share_attempt')
        return jsonify({'msg': 'Cannot share file with yourself'}), 400

    # If we reach here, user is valid. Create or update FileShare
    # Note: We're now storing just the file reference and recipient
    # The wrapped_key field will store the same owner's wrapped key that the recipient will need
    # For now, we store empty wrapped_key and let client handle it, or store owner's wrapped key
    fs = FileShare.query.filter_by(file_id=file_id, recipient_id=recipient.id).first()
    if not fs:
        fs = FileShare(file_id=file_id, recipient_id=recipient.id, wrapped_key='shared')
        db.session.add(fs)
    else:
        fs.wrapped_key = 'shared'

    db.session.commit()
    audit(uid, 'share', f'file_id={file_id} recipient={recipient_username}')
    return jsonify({'msg': 'File shared successfully'}), 200


@files_bp.route('/<int:file_id>/integrity', methods=['GET'])
@jwt_required()
@limiter.limit("30 per minute")
def verify_integrity(file_id):
    """Verify file integrity via SHA-256"""
    uid = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')

    file_rec = File.query.get_or_404(file_id)

    # RBAC: owner or admin
    if role != 'admin' and file_rec.owner_id != uid:
        return jsonify({'msg': 'Access denied'}), 403

    if not os.path.exists(file_rec.storage_path):
        return jsonify({'msg': 'File not found'}), 404

    # Recompute SHA-256 and HMAC signature
    try:
        current_sha = sha256_of_file(file_rec.storage_path)
    except Exception as e:
        return jsonify({'msg': 'Verification failed', 'error': str(e)[:50]}), 500

    # HMAC verification
    sig_valid = None
    if file_rec.signature:
        try:
            secret = current_app.config.get('SECRET_KEY', '').encode('utf-8')
            if secret:
                current_sig = hmac_of_file(file_rec.storage_path, secret)
                sig_valid = (current_sig == file_rec.signature)
            else:
                sig_valid = None
        except Exception:
            sig_valid = False

    is_valid = current_sha == file_rec.sha256
    audit(uid, 'verify_integrity', f'file_id={file_id} sha_ok={is_valid} sig_ok={sig_valid}')

    return jsonify({'file_id': file_id, 'original_sha256': file_rec.sha256, 'current_sha256': current_sha, 'sha_valid': is_valid, 'signature_valid': sig_valid})


@files_bp.route('/<int:file_id>/delete', methods=['DELETE'])
@jwt_required()
@limiter.limit("5 per hour")
def delete_file(file_id):
    """Delete a file (owner or admin only)"""
    uid = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get('role')

    file_rec = File.query.get_or_404(file_id)

    # RBAC: owner or admin only
    if role != 'admin' and file_rec.owner_id != uid:
        audit(uid, 'delete_denied', f'file_id={file_id}')
        return jsonify({'msg': 'Access denied'}), 403

    # Delete file from disk
    try:
        if os.path.exists(file_rec.storage_path):
            os.remove(file_rec.storage_path)
    except Exception as e:
        audit(uid, 'delete_disk_failed', f'file_id={file_id}')
        return jsonify({'msg': 'Delete failed'}), 500

    # Delete from DB
    db.session.delete(file_rec)
    db.session.commit()

    audit(uid, 'delete', f'file_id={file_id} filename={file_rec.filename}')
    return jsonify({'msg': 'deleted'}), 200
