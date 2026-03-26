from passlib.hash import bcrypt
from itsdangerous import URLSafeTimedSerializer, BadSignature
from starlette.middleware.sessions import SessionMiddleware
from starlette.requests import Request
from starlette.responses import RedirectResponse
import os
from .db import query_one, execute

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.verify(password, hashed)

def authenticate_user(username_or_email: str, password: str) -> dict | None:
    """Authenticate user by username/email and password"""
    # Try username first, then email
    user = query_one(
        "SELECT id, username, email, password_hash, is_admin FROM user WHERE username = ? OR email = ?",
        [username_or_email, username_or_email]
    )
    
    if user and verify_password(password, user["password_hash"]):
        return {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "is_admin": bool(user["is_admin"])
        }
    return None

def create_user(username: str, email: str, password: str, is_admin: bool = False) -> int:
    """Create a new user"""
    password_hash = hash_password(password)
    return execute(
        "INSERT INTO user (username, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
        [username, email, password_hash, 1 if is_admin else 0]
    )

def get_current_user(request: Request) -> dict | None:
    """Get current user from session"""
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    
    user = query_one(
        "SELECT id, username, email, is_admin FROM user WHERE id = ?",
        [user_id]
    )
    
    if user:
        return {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "is_admin": bool(user["is_admin"])
        }
    return None

def login_user(request: Request, user: dict, remember_me: bool = False):
    """Log in a user by setting session"""
    request.session["user_id"] = user["id"]
    request.session["csrf_token"] = generate_csrf_token(request)
    if remember_me:
        request.session["remember_me"] = True
    
    # Update last login
    execute("UPDATE user SET date_updated = datetime('now') WHERE id = ?", [user["id"]])

def logout_user(request: Request):
    """Log out current user"""
    request.session.clear()

def require_auth(request: Request):
    """Require authentication, redirect to login if not authenticated"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    return user

def generate_csrf_token(request: Request) -> str:
    """Generate CSRF token for the session"""
    secret_key = os.getenv("SECRET_KEY", "change-me")
    serializer = URLSafeTimedSerializer(secret_key)
    
    # Use session ID or create one
    session_id = request.session.get("_session_id")
    if not session_id:
        import uuid
        session_id = str(uuid.uuid4())
        request.session["_session_id"] = session_id
    
    return serializer.dumps(session_id)

def verify_csrf_token(request: Request, token: str) -> bool:
    """Verify CSRF token"""
    try:
        secret_key = os.getenv("SECRET_KEY", "change-me")
        serializer = URLSafeTimedSerializer(secret_key)
        session_id = request.session.get("_session_id")
        
        if not session_id:
            return False
        
        decoded_session_id = serializer.loads(token, max_age=3600)  # 1 hour
        return decoded_session_id == session_id
    except BadSignature:
        return False