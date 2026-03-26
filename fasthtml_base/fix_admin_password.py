"""Fix admin password to 'admin123'"""
from core.auth import hash_password
from core.db import execute

# Set admin password to 'admin123'
password_hash = hash_password('admin123')
execute("UPDATE user SET password_hash = ? WHERE username = 'admin'", [password_hash])
print("OK Admin password set to: admin123")
