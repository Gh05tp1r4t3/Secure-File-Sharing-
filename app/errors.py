"""Error handlers for the Flask app"""
from flask import jsonify


class AppError(Exception):
    """Base error for the app"""
    def __init__(self, msg, status_code=400):
        self.msg = msg
        self.status_code = status_code


def register_error_handlers(app):
    """Register error handlers with Flask app"""
    
    @app.errorhandler(AppError)
    def handle_app_error(e):
        return jsonify({'msg': e.msg}), e.status_code
    
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'msg': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({'msg': 'Internal server error'}), 500
    
    @app.errorhandler(413)
    def request_entity_too_large(e):
        return jsonify({'msg': 'Payload too large'}), 413
