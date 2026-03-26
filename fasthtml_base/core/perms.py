from .db import query_one

def can_write_timeline(user: dict | None, timeline_slug: str) -> bool:
    """Check if user can write to a timeline"""
    if not user:
        return False
    
    # Admin can write to any timeline
    if user.get("is_admin"):
        return True
    
    # Owner can write to their timeline
    timeline = query_one(
        "SELECT owner_user_id FROM timeline WHERE slug = ?",
        [timeline_slug]
    )
    
    if timeline:
        return timeline["owner_user_id"] == user["id"]
    
    return False

def can_read_timeline(user: dict | None, timeline_slug: str) -> bool:
    """Check if user can read a timeline"""
    timeline = query_one(
        "SELECT is_public, owner_user_id FROM timeline WHERE slug = ?",
        [timeline_slug]
    )
    
    if not timeline:
        return False
    
    # Public timelines can be read by anyone
    if timeline["is_public"]:
        return True
    
    # Private timelines can only be read by owner or admin
    if not user:
        return False
    
    return (user.get("is_admin") or 
            timeline["owner_user_id"] == user["id"])

def can_admin_access(user: dict | None) -> bool:
    """Check if user can access admin functionality"""
    return user and user.get("is_admin", False)