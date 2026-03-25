from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from . import db, limiter
from .models import User, Audit
import pyotp
from flask_jwt_extended import create_access_token
from flask_jwt_extended import jwt_required
import base64
import re

auth_bp = Blueprint('auth', __name__)

# Input validation helpers
def validate_username(username):
    """Check username format (alphanumeric, 3-20 chars)"""
    if not username or len(username) < 3 or len(username) > 20:
        return False
    return re.match(r'^[a-zA-Z0-9_-]+$', username) is not None

def validate_password(password):
    """Check password strength (min 8 chars, at least one digit, one letter)"""
    if not password or len(password) < 8 or len(password) > 128:
        return False
    has_digit = any(c.isdigit() for c in password)
    has_letter = any(c.isalpha() for c in password)
    return has_digit and has_letter

def audit(user_id, action, details=None):
    """Log an action to the audit table"""
    a = Audit(user_id=user_id, action=action, details=details)
    db.session.add(a)
    db.session.commit()


@auth_bp.route('/register', methods=['POST'])
@limiter.limit("5 per hour")
def register():
    """Register a new user with MFA"""
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')
    role = data.get('role', 'viewer').lower()
    public_key = data.get('public_key', '').strip()

    # Validate input
    if not validate_username(username):
        return jsonify({'msg': 'Invalid username (3-20 alphanumeric chars)'}), 400
    if not validate_password(password):
        return jsonify({'msg': 'Password must be 8+ chars, with letters and digits'}), 400
    if role not in ['admin', 'editor', 'viewer']:
        return jsonify({'msg': 'Invalid role'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'msg': 'Username already exists'}), 400

    pwd_hash = generate_password_hash(password)
    totp_secret = pyotp.random_base32()

    u = User(username=username, password_hash=pwd_hash, role=role, totp_secret=totp_secret, public_key=public_key)
    db.session.add(u)
    db.session.commit()

    audit(u.id, 'register', f'role={role}')

    # return provisioning URI so user can add to an authenticator app
    totp = pyotp.TOTP(totp_secret)
    provisioning_uri = totp.provisioning_uri(name=username, issuer_name='SecureFileShare')

    return jsonify({'msg': 'registered', 'totp_provisioning_uri': provisioning_uri}), 201


@auth_bp.route('/login', methods=['POST'])
@limiter.limit("10 per minute")
def login():
    """Login with username, password, and TOTP code"""
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')
    totp_code = data.get('totp_code', '')

    if not username or not password or not totp_code:
        return jsonify({'msg': 'Invalid credentials'}), 401

    u = User.query.filter_by(username=username).first()
    if not u or not check_password_hash(u.password_hash, password):
        audit(None, 'login_failed', f'username={username}')
        return jsonify({'msg': 'Invalid credentials'}), 401

    totp = pyotp.TOTP(u.totp_secret)
    if not totp.verify(totp_code):
        audit(u.id, 'login_failed_totp')
        return jsonify({'msg': 'Invalid credentials'}), 401

    additional_claims = {'role': u.role, 'username': u.username}
    token = create_access_token(identity=str(u.id), additional_claims=additional_claims)

    audit(u.id, 'login', 'successful')
    return jsonify({'access_token': token, 'public_key': u.public_key}), 200


@auth_bp.route('/debug/totp/<username>', methods=['GET'])
def debug_totp(username):
    """
    [DEBUG ONLY] Get current TOTP code for a user.
    Remove this endpoint in production!
    Only for development/testing — never expose in production.
    """
    u = User.query.filter_by(username=username).first()
    if not u:
        return jsonify({'msg': 'User not found'}), 404
    
    totp = pyotp.TOTP(u.totp_secret)
    current_code = totp.now()
    
    return jsonify({
        'username': username,
        'totp_code': current_code,
        'expires_in_seconds': 30 - (int(u.id) % 30),  # rough estimate
        'secret': u.totp_secret,
        'warning': 'This endpoint is for DEBUG only. Remove before production!'
    }), 200


@auth_bp.route('/public_key/<username>', methods=['GET'])
@jwt_required()
def public_key_lookup(username):
    """Return a user's public key so other users can wrap keys for sharing.

    This endpoint requires authentication to avoid anonymous enumeration.
    """
    u = User.query.filter_by(username=username).first()
    if not u:
        return jsonify({'msg': 'User not found'}), 404
    if not u.public_key:
        return jsonify({'msg': 'User has no public key registered'}), 404
    return jsonify({'username': username, 'public_key': u.public_key}), 200
