"""Export/Import data across all modules."""
import csv
import io
import json
from datetime import datetime
from typing import Dict, Any, List
from core.db import query_all

def export_all_data(user_id: int) -> Dict[str, str]:
    """
    Export all user data as CSV/JSON.
    Returns dict with module_name: csv_content
    """
    exports = {}
    
    # Export Analytics
    earnings = query_all("SELECT * FROM earnings WHERE user_id = ? ORDER BY date DESC", [user_id])
    if earnings:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=earnings[0].keys())
        writer.writeheader()
        writer.writerows(earnings)
        exports['analytics'] = output.getvalue()
    
    # Export Messages/Fans
    fans = query_all("SELECT * FROM fan WHERE user_id = ? ORDER BY created_at DESC", [user_id])
    if fans:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=fans[0].keys())
        writer.writeheader()
        writer.writerows(fans)
        exports['fans'] = output.getvalue()
    
    # Export Message Templates
    templates = query_all("SELECT * FROM message_template WHERE user_id = ? ORDER BY name", [user_id])
    if templates:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=templates[0].keys())
        writer.writeheader()
        writer.writerows(templates)
        exports['message_templates'] = output.getvalue()
    
    # Export Planner
    posts = query_all("SELECT * FROM post_schedule WHERE user_id = ? ORDER BY post_date", [user_id])
    if posts:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=posts[0].keys())
        writer.writeheader()
        writer.writerows(posts)
        exports['planner'] = output.getvalue()
    
    # Export Wardrobe
    wardrobe = query_all("SELECT * FROM wardrobe_item WHERE user_id = ? ORDER BY name", [user_id])
    if wardrobe:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=wardrobe[0].keys())
        writer.writeheader()
        writer.writerows(wardrobe)
        exports['wardrobe'] = output.getvalue()
    
    return exports


def export_full_backup(user_id: int) -> str:
    """Export complete backup as JSON."""
    from core.db import query_all
    
    backup = {
        'export_date': datetime.now().isoformat(),
        'user_id': user_id,
        'earnings': query_all("SELECT * FROM earnings WHERE user_id = ?", [user_id]),
        'fans': query_all("SELECT * FROM fan WHERE user_id = ?", [user_id]),
        'message_threads': query_all("SELECT * FROM message_thread WHERE user_id = ?", [user_id]),
        'message_templates': query_all("SELECT * FROM message_template WHERE user_id = ?", [user_id]),
        'scheduled_posts': query_all("SELECT * FROM post_schedule WHERE user_id = ?", [user_id]),
        'wardrobe_items': query_all("SELECT * FROM wardrobe_item WHERE user_id = ?", [user_id]),
    }
    
    return json.dumps(backup, indent=2, default=str)
