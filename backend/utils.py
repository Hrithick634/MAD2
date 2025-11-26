from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from flask import jsonify
from models import get_db, close_db, User

def hash_password(password):
    return generate_password_hash(password)

def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        current_user_id = get_jwt_identity()
        db = get_db()
        try:
            user = db.query(User).filter(User.id == current_user_id).first()
            if not user or user.role != 'admin':
                return jsonify({'error': 'Admin access required'}), 403
            return fn(*args, **kwargs)
        finally:
            close_db(db)
    return wrapper

def user_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        current_user_id = get_jwt_identity()
        db = get_db()
        try:
            user = db.query(User).filter(User.id == current_user_id).first()
            if not user:
                return jsonify({'error': 'User not found'}), 404
            return fn(*args, **kwargs)
        finally:
            close_db(db)
    return wrapper
