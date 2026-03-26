"""Webhook system for external integrations."""
import json
import hmac
import hashlib
import httpx
from typing import Dict, Any, List, Optional
from datetime import datetime
from core.db import query_all, query_one, execute

EVENT_TYPES = [
    'post_scheduled',
    'post_due',
    'earnings_import',
    'message_received',
    'wardrobe_worn'
]


def create_webhook(user_id: int, name: str, url: str, event_type: str, secret_key: str = "") -> int:
    """Create a new webhook configuration."""
    webhook_id = execute("""
        INSERT INTO webhook_config (user_id, name, url, event_type, secret_key)
        VALUES (?, ?, ?, ?, ?)
    """, [user_id, name, url, event_type, secret_key])
    return webhook_id


def get_user_webhooks(user_id: int, active_only: bool = False) -> List[Dict[str, Any]]:
    """Get all webhooks for a user."""
    sql = "SELECT * FROM webhook_config WHERE user_id = ?"
    params = [user_id]
    
    if active_only:
        sql += " AND is_active = 1"
    
    sql += " ORDER BY created_at DESC"
    return query_all(sql, params)


def get_webhooks_for_event(user_id: int, event_type: str) -> List[Dict[str, Any]]:
    """Get active webhooks for a specific event type."""
    return query_all("""
        SELECT * FROM webhook_config
        WHERE user_id = ? AND event_type = ? AND is_active = 1
    """, [user_id, event_type])


def toggle_webhook(webhook_id: int, active: bool = True) -> None:
    """Enable or disable a webhook."""
    execute("""
        UPDATE webhook_config
        SET is_active = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, [1 if active else 0, webhook_id])


def delete_webhook(webhook_id: int) -> None:
    """Delete a webhook configuration."""
    execute("DELETE FROM webhook_config WHERE id = ?", [webhook_id])


def log_webhook_call(webhook_id: int, event_type: str, payload: Dict, response_code: int = None, 
                     response_body: str = None, success: bool = False) -> None:
    """Log a webhook call."""
    execute("""
        INSERT INTO webhook_log 
        (webhook_id, event_type, payload, response_code, response_body, success)
        VALUES (?, ?, ?, ?, ?, ?)
    """, [webhook_id, event_type, json.dumps(payload), response_code, response_body, 1 if success else 0])


def trigger_webhook(user_id: int, event_type: str, payload: Dict[str, Any]) -> int:
    """
    Trigger webhooks for a specific event.
    Returns count of successful webhook calls.
    """
    webhooks = get_webhooks_for_event(user_id, event_type)
    success_count = 0
    
    for webhook in webhooks:
        try:
            # Prepare payload
            webhook_payload = {
                'event_type': event_type,
                'timestamp': datetime.now().isoformat(),
                'data': payload
            }
            
            headers = {'Content-Type': 'application/json'}
            
            # Add HMAC signature if secret key exists
            if webhook['secret_key']:
                signature = hmac.new(
                    webhook['secret_key'].encode(),
                    json.dumps(webhook_payload).encode(),
                    hashlib.sha256
                ).hexdigest()
                headers['X-Webhook-Signature'] = signature
            
            # Send POST request (with timeout)
            with httpx.Client(timeout=10.0) as client:
                response = client.post(
                    webhook['url'],
                    json=webhook_payload,
                    headers=headers
                )
                
                success = response.status_code in [200, 201, 202, 204]
                log_webhook_call(
                    webhook['id'],
                    event_type,
                    webhook_payload,
                    response.status_code,
                    response.text[:500],  # Truncate long responses
                    success
                )
                
                if success:
                    success_count += 1
        
        except Exception as e:
            log_webhook_call(
                webhook['id'],
                event_type,
                webhook_payload,
                None,
                str(e),
                False
            )
    
    return success_count


def get_recent_logs(webhook_id: int, limit: int = 20) -> List[Dict[str, Any]]:
    """Get recent webhook logs."""
    return query_all("""
        SELECT * FROM webhook_log
        WHERE webhook_id = ?
        ORDER BY created_at DESC
        LIMIT ?
    """, [webhook_id, limit])
