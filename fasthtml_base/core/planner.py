"""Content planner module for scheduling posts."""
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from core.db import query_all, query_one, execute

POST_TYPES = ['ppv', 'free', 'story', 'reel', 'message']
POST_STATUSES = ['draft', 'scheduled', 'posted', 'cancelled']

def create_post(
    user_id: int,
    post_date: str,
    post_type: str,
    title: str,
    caption: str = "",
    notes: str = "",
    revenue_target: int = 0,
    status: str = "draft"
) -> int:
    """Create a new scheduled post."""
    post_id = execute("""
        INSERT INTO post_schedule 
        (user_id, post_date, post_type, status, title, caption, notes, revenue_target)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, [user_id, post_date, post_type, status, title, caption, notes, revenue_target])
    return post_id


def update_post(
    post_id: int,
    post_date: str = None,
    post_type: str = None,
    status: str = None,
    title: str = None,
    caption: str = None,
    notes: str = None,
    revenue_target: int = None,
    actual_revenue: int = None
) -> None:
    """Update a scheduled post."""
    updates = []
    params = []
    
    if post_date is not None:
        updates.append("post_date = ?")
        params.append(post_date)
    if post_type is not None:
        updates.append("post_type = ?")
        params.append(post_type)
    if status is not None:
        updates.append("status = ?")
        params.append(status)
        if status == 'posted':
            updates.append("posted_at = ?")
            params.append(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    if title is not None:
        updates.append("title = ?")
        params.append(title)
    if caption is not None:
        updates.append("caption = ?")
        params.append(caption)
    if notes is not None:
        updates.append("notes = ?")
        params.append(notes)
    if revenue_target is not None:
        updates.append("revenue_target = ?")
        params.append(revenue_target)
    if actual_revenue is not None:
        updates.append("actual_revenue = ?")
        params.append(actual_revenue)
    
    if updates:
        updates.append("updated_at = CURRENT_TIMESTAMP")
        sql = f"UPDATE post_schedule SET {', '.join(updates)} WHERE id = ?"
        params.append(post_id)
        execute(sql, params)


def delete_post(post_id: int) -> None:
    """Delete a scheduled post."""
    execute("DELETE FROM post_schedule WHERE id = ?", [post_id])


def get_post(post_id: int) -> Optional[Dict[str, Any]]:
    """Get a single post by ID."""
    return query_one("SELECT * FROM post_schedule WHERE id = ?", [post_id])


def get_posts_by_date_range(
    user_id: int,
    start_date: str,
    end_date: str,
    post_type: str = None,
    status: str = None
) -> List[Dict[str, Any]]:
    """Get posts within a date range with optional filters."""
    sql = """
        SELECT * FROM post_schedule
        WHERE user_id = ? AND post_date >= ? AND post_date <= ?
    """
    params = [user_id, start_date, end_date]
    
    if post_type:
        sql += " AND post_type = ?"
        params.append(post_type)
    
    if status:
        sql += " AND status = ?"
        params.append(status)
    
    sql += " ORDER BY post_date ASC, created_at ASC"
    
    return query_all(sql, params)


def get_calendar_data(user_id: int, year: int, month: int) -> Dict[str, List[Dict[str, Any]]]:
    """
    Get posts for a specific month organized by day.
    Returns dict with date strings as keys and list of posts as values.
    """
    # Get first and last day of month
    first_day = datetime(year, month, 1)
    if month == 12:
        last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = datetime(year, month + 1, 1) - timedelta(days=1)
    
    start_date = first_day.strftime('%Y-%m-%d')
    end_date = last_day.strftime('%Y-%m-%d')
    
    posts = get_posts_by_date_range(user_id, start_date, end_date)
    
    # Organize by date
    calendar_data = {}
    for post in posts:
        date_key = post['post_date']
        if date_key not in calendar_data:
            calendar_data[date_key] = []
        calendar_data[date_key].append(post)
    
    return calendar_data


def get_stats_summary(user_id: int, year: int, month: int) -> Dict[str, Any]:
    """Get summary statistics for a month."""
    first_day = datetime(year, month, 1)
    if month == 12:
        last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = datetime(year, month + 1, 1) - timedelta(days=1)
    
    start_date = first_day.strftime('%Y-%m-%d')
    end_date = last_day.strftime('%Y-%m-%d')
    
    stats = query_one("""
        SELECT 
            COUNT(*) as total_posts,
            SUM(CASE WHEN status = 'draft' THEN 1 ELSE 0 END) as draft_count,
            SUM(CASE WHEN status = 'scheduled' THEN 1 ELSE 0 END) as scheduled_count,
            SUM(CASE WHEN status = 'posted' THEN 1 ELSE 0 END) as posted_count,
            SUM(CASE WHEN post_type = 'ppv' THEN 1 ELSE 0 END) as ppv_count,
            SUM(CASE WHEN post_type = 'free' THEN 1 ELSE 0 END) as free_count,
            SUM(revenue_target) as total_target,
            SUM(actual_revenue) as total_revenue
        FROM post_schedule
        WHERE user_id = ? AND post_date >= ? AND post_date <= ?
    """, [user_id, start_date, end_date])
    
    return stats or {
        'total_posts': 0,
        'draft_count': 0,
        'scheduled_count': 0,
        'posted_count': 0,
        'ppv_count': 0,
        'free_count': 0,
        'total_target': 0,
        'total_revenue': 0
    }


def format_cents(cents: int) -> str:
    """Format integer cents as dollar string."""
    if cents is None:
        return "$0.00"
    dollars = cents / 100
    return f"${dollars:,.2f}"


def link_wardrobe_to_post(post_id: int, wardrobe_ids: list) -> None:
    """Link wardrobe items to a post."""
    # First clear existing links
    execute("DELETE FROM post_wardrobe WHERE post_id = ?", [post_id])
    
    # Add new links
    for wardrobe_id in wardrobe_ids:
        execute("INSERT INTO post_wardrobe (post_id, wardrobe_id) VALUES (?, ?)", 
                [post_id, wardrobe_id])


def get_post_wardrobe(post_id: int) -> list:
    """Get wardrobe items linked to a post."""
    return query_all("""
        SELECT w.* FROM wardrobe_item w
        JOIN post_wardrobe pw ON w.id = pw.wardrobe_id
        WHERE pw.post_id = ?
    """, [post_id])


def get_wardrobe_for_posts(post_ids: list) -> Dict[int, list]:
    """Get wardrobe items for multiple posts. Returns dict of post_id -> wardrobe items."""
    if not post_ids:
        return {}
    
    placeholders = ','.join('?' * len(post_ids))
    items = query_all(f"""
        SELECT pw.post_id, w.* FROM wardrobe_item w
        JOIN post_wardrobe pw ON w.id = pw.wardrobe_id
        WHERE pw.post_id IN ({placeholders})
    """, post_ids)
    
    # Organize by post_id
    result = {}
    for item in items:
        post_id = item['post_id']
        if post_id not in result:
            result[post_id] = []
        result[post_id].append(item)
    
    return result
