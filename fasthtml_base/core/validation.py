import re
from typing import Tuple

def validate_username(username: str) -> Tuple[bool, str]:
    """Validate username format and constraints"""
    if not username:
        return False, "Username is required"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    
    if len(username) > 30:
        return False, "Username must be no more than 30 characters long"
    
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        return False, "Username can only contain letters, numbers, hyphens, and underscores"
    
    if username.startswith('-') or username.startswith('_'):
        return False, "Username cannot start with a hyphen or underscore"
    
    return True, ""

def validate_email(email: str) -> Tuple[bool, str]:
    """Validate email format"""
    if not email:
        return False, "Email is required"
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        return False, "Please enter a valid email address"
    
    if len(email) > 254:
        return False, "Email address is too long"
    
    return True, ""

def validate_password(password: str) -> Tuple[bool, str]:
    """Validate password - simplified for testing"""
    if not password:
        return False, "Password is required"
    
    # Just check minimum length
    if len(password) < 4:
        return False, "Password must be at least 4 characters long"
    
    return True, ""

def validate_registration_form(username: str, email: str, password: str, confirm_password: str) -> Tuple[bool, str]:
    """Validate complete registration form - simplified for testing"""
    # Check username
    valid, error = validate_username(username)
    if not valid:
        return False, error
    
    # Check email
    valid, error = validate_email(email)
    if not valid:
        return False, error
    
    # Check password (simplified)
    valid, error = validate_password(password)
    if not valid:
        return False, error
    
    # Check password confirmation
    if password != confirm_password:
        return False, "Passwords do not match"
    
    return True, ""

def sanitize_input(text: str) -> str:
    """Basic input sanitization"""
    if not text:
        return ""
    
    # Remove null bytes and control characters
    text = text.replace('\x00', '').replace('\r', '').replace('\n', ' ')
    
    # Trim whitespace
    text = text.strip()
    
    return text