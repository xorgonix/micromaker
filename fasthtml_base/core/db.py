import sqlite3
import os
from contextlib import contextmanager
from pathlib import Path

# Configurable DB path - defaults to fasthtml_base/db.sqlite
DB_PATH = os.getenv("DB_PATH", os.path.join(os.path.dirname(__file__), "..", "db.sqlite"))

@contextmanager
def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
    finally:
        con.close()

def query_all(sql, params=()):
    with get_db() as db:
        cur = db.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]

def query_one(sql, params=()):
    with get_db() as db:
        cur = db.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None

def execute(sql, params=()):
    with get_db() as db:
        cur = db.execute(sql, params)
        db.commit()
        return cur.lastrowid

def ensure_migration_table():
    """Create migration tracking table if it doesn't exist"""
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS migration_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT UNIQUE NOT NULL,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()

def is_migration_applied(filename):
    """Check if a migration has already been applied"""
    result = query_one("SELECT id FROM migration_history WHERE filename = ?", [filename])
    return result is not None

def mark_migration_applied(filename):
    """Mark a migration as applied"""
    execute("INSERT INTO migration_history (filename) VALUES (?)", [filename])

def run_migrations():
    """Run all migration files in order, skipping already applied ones"""
    ensure_migration_table()
    
    migrations_dir = Path("migrations")
    if not migrations_dir.exists():
        print("No migrations directory found")
        return
    
    migration_files = sorted(migrations_dir.glob("*.sql"))
    
    for migration_file in migration_files:
        filename = migration_file.name
        
        if is_migration_applied(filename):
            print(f">> Migration {filename} already applied, skipping")
            continue
            
        print(f"Running migration: {filename}")
        try:
            with open(migration_file, 'r') as f:
                sql_content = f.read()
            
            with get_db() as db:
                # Split by semicolon and execute each statement
                statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
                for statement in statements:
                    db.execute(statement)
                db.commit()
            
            mark_migration_applied(filename)
            print(f"OK Migration {filename} completed")
        except Exception as e:
            print(f"ERROR Migration {filename} failed: {e}")
            raise

def init_admin_user():
    """Initialize admin user from environment variables"""
    from dotenv import load_dotenv
    from passlib.hash import bcrypt
    
    load_dotenv()
    
    admin_user = os.getenv("ADMIN_USER", "admin")
    admin_pass = os.getenv("ADMIN_PASS", "supersecret")
    
    # Check if admin user already exists
    existing = query_one("SELECT id FROM user WHERE username = ?", [admin_user])
    
    if not existing:
        password_hash = bcrypt.hash(admin_pass)
        user_id = execute(
            "INSERT INTO user (username, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
            [admin_user, f"{admin_user}@example.com", password_hash, 1]
        )
        print(f"OK Created admin user: {admin_user}")
        return user_id
    else:
        print(f"OK Admin user {admin_user} already exists")
        return existing["id"]

def setup_database():
    """Complete database setup: migrations and admin user"""
    print("Setting up database...")
    run_migrations()
    init_admin_user()
    print("OK Database setup complete")