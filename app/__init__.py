import os
from flask import Flask, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
jwt = JWTManager()
limiter = Limiter(key_func=get_remote_address)


def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')

    # ensure upload folder exists
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)

    db.init_app(app)
    jwt.init_app(app)

    # Initialize security extensions
    CORS(app, resources={r"/auth/*": {"origins": "*"}, r"/files/*": {"origins": "*"}})
    limiter.init_app(app)

    with app.app_context():
        from . import models
        db.create_all()

    # register blueprints
    from .auth import auth_bp
    from .routes import files_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(files_bp, url_prefix='/files')
    # Serve frontend files (if present) as default root page
    FRONTEND_DIR = os.path.join(os.getcwd(), 'frontend')

    @app.route('/')
    def index():
        index_path = os.path.join(FRONTEND_DIR, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(FRONTEND_DIR, 'index.html')
        return jsonify({
            'service': 'Secure File Share (prototype)',
            'endpoints': {
                '/auth/register': 'POST - register (username,password,role,public_key) -> returns totp provisioning URI',
                '/auth/login': 'POST - login (username,password,totp_code) -> returns access_token',
                '/files/': 'GET - list files (requires Bearer token)',
                '/files/upload': 'POST - upload file (multipart/form-data, field name: file)',
                '/files/<id>/download': 'GET - download file (owner/admin only)'
            }
        })

    @app.route('/frontend/<path:filename>')
    def frontend_static(filename):
        # serve other frontend assets (JS/CSS)
        if os.path.exists(os.path.join(FRONTEND_DIR, filename)):
            return send_from_directory(FRONTEND_DIR, filename)
        return ('', 404)

    return app
