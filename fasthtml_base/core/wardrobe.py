"""Wardrobe tracker module for outfit performance tracking."""
from typing import List, Dict, Any, Optional
from core.db import query_all, query_one, execute

CATEGORIES = ['lingerie', 'casual', 'cosplay', 'athletic', 'formal', 'swimwear', 'other']

def create_item(
    user_id: int,
    name: str,
    description: str = "",
    category: str = "other",
    tags: str = "",
    color_primary: str = "",
    photo_url: str = "",
    notes: str = ""
) -> int:
    """Create a new wardrobe item."""
    item_id = execute("""
        INSERT INTO wardrobe_item 
        (user_id, name, description, category, tags, color_primary, photo_url, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, [user_id, name, description, category, tags, color_primary, photo_url, notes])
    return item_id


def update_item(
    item_id: int,
    name: str = None,
    description: str = None,
    category: str = None,
    tags: str = None,
    color_primary: str = None,
    photo_url: str = None,
    notes: str = None
) -> None:
    """Update a wardrobe item."""
    updates = []
    params = []
    
    if name is not None:
        updates.append("name = ?")
        params.append(name)
    if description is not None:
        updates.append("description = ?")
        params.append(description)
    if category is not None:
        updates.append("category = ?")
        params.append(category)
    if tags is not None:
        updates.append("tags = ?")
        params.append(tags)
    if color_primary is not None:
        updates.append("color_primary = ?")
        params.append(color_primary)
    if photo_url is not None:
        updates.append("photo_url = ?")
        params.append(photo_url)
    if notes is not None:
        updates.append("notes = ?")
        params.append(notes)
    
    if updates:
        updates.append("updated_at = CURRENT_TIMESTAMP")
        sql = f"UPDATE wardrobe_item SET {', '.join(updates)} WHERE id = ?"
        params.append(item_id)
        execute(sql, params)


def update_performance(
    item_id: int,
    tips: int = 0,
    ppv_revenue: int = 0,
    last_worn_date: str = None
) -> None:
    """Update performance metrics for an item."""
    execute("""
        UPDATE wardrobe_item 
        SET times_worn = times_worn + 1,
            total_tips = total_tips + ?,
            total_ppv_revenue = total_ppv_revenue + ?,
            last_worn_date = COALESCE(?, last_worn_date),
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, [tips, ppv_revenue, last_worn_date, item_id])


def delete_item(item_id: int) -> None:
    """Delete a wardrobe item."""
    execute("DELETE FROM wardrobe_item WHERE id = ?", [item_id])


def get_item(item_id: int) -> Optional[Dict[str, Any]]:
    """Get a single wardrobe item by ID."""
    return query_one("SELECT * FROM wardrobe_item WHERE id = ?", [item_id])


def get_all_items(
    user_id: int,
    category: str = None,
    sort_by: str = "created_at"
) -> List[Dict[str, Any]]:
    """
    Get all wardrobe items for a user.
    
    sort_by options: 'created_at', 'name', 'performance', 'times_worn'
    """
    sql = "SELECT * FROM wardrobe_item WHERE user_id = ?"
    params = [user_id]
    
    if category and category != "all":
        sql += " AND category = ?"
        params.append(category)
    
    # Sort order
    if sort_by == "name":
        sql += " ORDER BY name ASC"
    elif sort_by == "performance":
        sql += " ORDER BY (total_tips + total_ppv_revenue) DESC"
    elif sort_by == "times_worn":
        sql += " ORDER BY times_worn DESC"
    else:
        sql += " ORDER BY created_at DESC"
    
    return query_all(sql, params)


def get_top_performers(user_id: int, limit: int = 5) -> List[Dict[str, Any]]:
    """Get top performing wardrobe items by revenue."""
    return query_all("""
        SELECT *,
               (total_tips + total_ppv_revenue) as total_revenue
        FROM wardrobe_item
        WHERE user_id = ? AND times_worn > 0
        ORDER BY total_revenue DESC
        LIMIT ?
    """, [user_id, limit])


def get_stats(user_id: int) -> Dict[str, Any]:
    """Get wardrobe statistics summary."""
    stats = query_one("""
        SELECT 
            COUNT(*) as total_items,
            SUM(times_worn) as total_wears,
            SUM(total_tips) as total_tips,
            SUM(total_ppv_revenue) as total_ppv,
            AVG(CASE WHEN times_worn > 0 THEN (total_tips + total_ppv_revenue) / times_worn ELSE 0 END) as avg_per_wear
        FROM wardrobe_item
        WHERE user_id = ?
    """, [user_id])
    
    return stats or {
        'total_items': 0,
        'total_wears': 0,
        'total_tips': 0,
        'total_ppv': 0,
        'avg_per_wear': 0
    }


def search_items(user_id: int, search_term: str) -> List[Dict[str, Any]]:
    """Search wardrobe items by name, tags, or description."""
    search_pattern = f"%{search_term}%"
    return query_all("""
        SELECT * FROM wardrobe_item
        WHERE user_id = ? 
        AND (name LIKE ? OR tags LIKE ? OR description LIKE ?)
        ORDER BY created_at DESC
    """, [user_id, search_pattern, search_pattern, search_pattern])


def format_cents(cents: int) -> str:
    """Format integer cents as dollar string."""
    if cents is None:
        return "$0.00"
    dollars = cents / 100
    return f"${dollars:,.2f}"


def calculate_roi(item: Dict[str, Any]) -> float:
    """Calculate ROI (revenue per wear) for an item."""
    if item['times_worn'] == 0:
        return 0.0
    total_revenue = (item['total_tips'] or 0) + (item['total_ppv_revenue'] or 0)
    return total_revenue / item['times_worn'] / 100  # Return in dollars
