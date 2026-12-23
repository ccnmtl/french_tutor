"""Decorators for API routes: 401 if signed out, 403 for the wrong role."""
from functools import wraps

from flask import jsonify

from .session import current_uid, is_faculty


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not current_uid():
            return jsonify({'error': 'authentication_required'}), 401
        return view(*args, **kwargs)
    return wrapper


def faculty_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not is_faculty():
            return jsonify({'error': 'faculty_only'}), 403
        return view(*args, **kwargs)
    return login_required(wrapper)
