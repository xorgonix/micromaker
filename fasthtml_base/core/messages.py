"""Messages module for fan DM management and templates."""
from typing import List, Dict, Any, Optional
from datetime import datetime
from core.db import query_all, query_one, execute


def get_or_create_fan(user_id: int, username: str, platform: str = "onlyfans") -> int:
    """Get or create a fan profile, returns fan_id."""
    existing = query_one("""
        SELECT id FROM fan 
        WHERE user_id = ? AND username = ? AND platform = ?
    """, [user_id, username, platform])
    
    if existing:
        return existing['id']
    
    # Create new fan
    fan_id = execute("""
        INSERT INTO fan (user_id, platform, platform_id, username, display_name)
        VALUES (?, ?, ?, ?, ?)
    """, [user_id, platform, username, username, username])
    
    return fan_id


def get_or_create_thread(user_id: int, fan_id: int) -> int:
    """Get or create message thread, returns thread_id."""
    existing = query_one("""
        SELECT id FROM message_thread
        WHERE user_id = ? AND fan_id = ?
    """, [user_id, fan_id])
    
    if existing:
        return existing['id']
    
    # Create new thread
    thread_id = execute("""
        INSERT INTO message_thread (user_id, fan_id)
        VALUES (?, ?)
    """, [user_id, fan_id])
    
    return thread_id


def get_threads_list(user_id: int, archived: bool = False, search: str = "", tier: str = "") -> List[Dict[str, Any]]:
    """Get list of message threads with fan info, optionally filtered."""
    sql = """
        SELECT 
            mt.id as thread_id,
            mt.unread_count,
            mt.last_msg_text,
            mt.last_msg_at,
            f.id as fan_id,
            f.username,
            f.display_name,
            f.tier,
            f.total_spend
        FROM message_thread mt
        JOIN fan f ON mt.fan_id = f.id
        WHERE mt.user_id = ? AND mt.is_archived = ?
    """
    params = [user_id, 1 if archived else 0]
    
    # Add search filter
    if search:
        sql += " AND (f.username LIKE ? OR f.display_name LIKE ?)"
        search_term = f"%{search}%"
        params.extend([search_term, search_term])
    
    # Add tier filter
    if tier:
        sql += " AND f.tier = ?"
        params.append(tier)
    
    sql += " ORDER BY mt.last_msg_at DESC"
    
    return query_all(sql, params)


def get_thread_messages(thread_id: int) -> List[Dict[str, Any]]:
    """Get all messages in a thread, ordered by time."""
    return query_all("""
        SELECT 
            id,
            from_creator,
            text,
            template_id,
            sent_at
        FROM message
        WHERE thread_id = ?
        ORDER BY sent_at ASC
    """, [thread_id])


def get_thread_with_fan(thread_id: int) -> Optional[Dict[str, Any]]:
    """Get thread info with fan details."""
    return query_one("""
        SELECT 
            mt.id as thread_id,
            mt.user_id,
            mt.unread_count,
            mt.last_msg_text,
            mt.last_msg_at,
            f.id as fan_id,
            f.username,
            f.display_name,
            f.tier,
            f.total_spend,
            f.total_messages,
            f.last_message_at,
            f.last_purchase_at
        FROM message_thread mt
        JOIN fan f ON mt.fan_id = f.id
        WHERE mt.id = ?
    """, [thread_id])


def send_message(thread_id: int, from_creator: bool, text: str, template_id: Optional[int] = None) -> int:
    """
    Send a message in a thread.
    Returns message_id.
    """
    # Insert message
    msg_id = execute("""
        INSERT INTO message (thread_id, from_creator, text, template_id)
        VALUES (?, ?, ?, ?)
    """, [thread_id, 1 if from_creator else 0, text, template_id])
    
    # Update thread last message
    execute("""
        UPDATE message_thread
        SET last_msg_text = ?,
            last_msg_at = datetime('now'),
            unread_count = CASE WHEN ? = 0 THEN unread_count + 1 ELSE unread_count END
        WHERE id = ?
    """, [text, 1 if from_creator else 0, thread_id])
    
    # Update fan total messages
    execute("""
        UPDATE fan
        SET total_messages = total_messages + 1,
            last_message_at = datetime('now')
        WHERE id = (SELECT fan_id FROM message_thread WHERE id = ?)
    """, [thread_id])
    
    return msg_id


def mark_thread_read(thread_id: int):
    """Mark all messages in thread as read."""
    execute("""
        UPDATE message_thread
        SET unread_count = 0
        WHERE id = ?
    """, [thread_id])


# Template Management
def get_templates(user_id: int, category: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get message templates for user."""
    if category:
        return query_all("""
            SELECT id, name, category, body, use_count, last_used_at
            FROM message_template
            WHERE user_id = ? AND category = ?
            ORDER BY use_count DESC, name ASC
        """, [user_id, category])
    else:
        return query_all("""
            SELECT id, name, category, body, use_count, last_used_at
            FROM message_template
            WHERE user_id = ?
            ORDER BY category ASC, name ASC
        """, [user_id])


def get_template(template_id: int) -> Optional[Dict[str, Any]]:
    """Get single template by ID."""
    return query_one("""
        SELECT id, user_id, name, category, body, use_count
        FROM message_template
        WHERE id = ?
    """, [template_id])


def create_template(user_id: int, name: str, body: str, category: str = "") -> int:
    """Create new message template."""
    return execute("""
        INSERT INTO message_template (user_id, name, category, body)
        VALUES (?, ?, ?, ?)
    """, [user_id, name, category, body])


def update_template(template_id: int, name: str, body: str, category: str = "") -> None:
    """Update existing template."""
    execute("""
        UPDATE message_template
        SET name = ?, category = ?, body = ?, date_updated = datetime('now')
        WHERE id = ?
    """, [name, category, body, template_id])


def delete_template(template_id: int) -> None:
    """Delete a template."""
    execute("DELETE FROM message_template WHERE id = ?", [template_id])


def use_template(template_id: int) -> str:
    """
    Mark template as used and return body text.
    Increments use count and updates last_used_at.
    """
    template = get_template(template_id)
    if not template:
        return ""
    
    execute("""
        UPDATE message_template
        SET use_count = use_count + 1,
            last_used_at = datetime('now')
        WHERE id = ?
    """, [template_id])
    
    return template['body']


def fill_template_vars(text: str, fan_name: str, creator_name: str = "Creator") -> str:
    """Replace template variables with actual values."""
    return (text
            .replace("{{fan_name}}", fan_name)
            .replace("{{creator_name}}", creator_name)
            .replace("{{FAN_NAME}}", fan_name.upper()))


def get_template_categories(user_id: int) -> List[str]:
    """Get list of unique template categories."""
    rows = query_all("""
        SELECT DISTINCT category
        FROM message_template
        WHERE user_id = ? AND category != ''
        ORDER BY category ASC
    """, [user_id])
    return [r['category'] for r in rows]


def format_cents_msg(cents: int) -> str:
    """Format integer cents as dollar string for messages."""
    if cents is None:
        return "$0"
    dollars = cents / 100
    return f"${dollars:,.0f}"
