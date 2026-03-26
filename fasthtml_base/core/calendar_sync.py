"""Google Calendar sync module."""
import os
import json
from datetime import datetime
from typing import Dict, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from core.db import query_one, execute

# OAuth 2.0 scopes
SCOPES = ['https://www.googleapis.com/auth/calendar']

# Credentials file path
CREDENTIALS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'credentials.json')

# Color map for different post types
POST_TYPE_COLORS = {
    'ppv': '10',      # Basil (green)
    'free': '9',      # Blueberry
    'story': '11',    # Tomato (red)
    'reel': '7',      # Peacock (blue)
    'message': '5'    # Banana (yellow)
}


def get_user_calendar_auth(user_id: int) -> Optional[Dict[str, Any]]:
    """Get Google Calendar auth for user."""
    return query_one("""
        SELECT * FROM google_calendar_auth WHERE user_id = ?
    """, [user_id])


def save_calendar_auth(
    user_id: int,
    access_token: str,
    refresh_token: Optional[str],
    token_expiry: str,
    calendar_id: str = 'primary'
) -> None:
    """Save or update Google Calendar auth."""
    existing = get_user_calendar_auth(user_id)
    stored_refresh_token = refresh_token or (existing['refresh_token'] if existing else None)
    
    if existing:
        execute("""
            UPDATE google_calendar_auth
            SET access_token = ?, refresh_token = ?, token_expiry = ?,
                calendar_id = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, [access_token, stored_refresh_token, token_expiry, calendar_id, user_id])
    else:
        execute("""
            INSERT INTO google_calendar_auth
            (user_id, access_token, refresh_token, token_expiry, calendar_id, sync_enabled)
            VALUES (?, ?, ?, ?, ?, 1)
        """, [user_id, access_token, stored_refresh_token, token_expiry, calendar_id])


def enable_sync(user_id: int, enabled: bool = True) -> None:
    """Enable or disable calendar sync for user."""
    execute("""
        UPDATE google_calendar_auth
        SET sync_enabled = ?, updated_at = CURRENT_TIMESTAMP
        WHERE user_id = ?
    """, [1 if enabled else 0, user_id])


def disconnect_calendar(user_id: int) -> None:
    """Disconnect Google Calendar for user."""
    execute("DELETE FROM google_calendar_auth WHERE user_id = ?", [user_id])


def parse_token_expiry(token_expiry: Optional[str]) -> Optional[datetime]:
    """Parse stored expiry timestamps safely."""
    if not token_expiry:
        return None

    try:
        return datetime.fromisoformat(token_expiry.replace('Z', '+00:00'))
    except ValueError:
        return None


def get_credentials(user_id: int) -> Optional[Credentials]:
    """Get Google credentials for user."""
    auth = get_user_calendar_auth(user_id)
    if not auth:
        return None
    
    creds = Credentials(
        token=auth['access_token'],
        refresh_token=auth['refresh_token'],
        token_uri='https://oauth2.googleapis.com/token',
        client_id=get_client_id(),
        client_secret=get_client_secret(),
        scopes=SCOPES
    )
    creds.expiry = parse_token_expiry(auth['token_expiry'])
    
    if creds.expired:
        if not creds.refresh_token:
            return None

        try:
            creds.refresh(Request())
            save_calendar_auth(
                user_id,
                creds.token,
                creds.refresh_token or auth['refresh_token'],
                creds.expiry.isoformat() if creds.expiry else None,
                auth['calendar_id'] or 'primary'
            )
        except Exception as e:
            print(f"Google Calendar token refresh failed: {e}")
            return None
    
    return creds


def get_client_id() -> str:
    """Get OAuth client ID from credentials.json."""
    if not os.path.exists(CREDENTIALS_FILE):
        return ""
    
    with open(CREDENTIALS_FILE) as f:
        creds_data = json.load(f)
        return creds_data.get('installed', creds_data.get('web', {})).get('client_id', '')


def get_client_secret() -> str:
    """Get OAuth client secret from credentials.json."""
    if not os.path.exists(CREDENTIALS_FILE):
        return ""
    
    with open(CREDENTIALS_FILE) as f:
        creds_data = json.load(f)
        return creds_data.get('installed', creds_data.get('web', {})).get('client_secret', '')


def create_oauth_flow(redirect_uri: str) -> Flow:
    """Create OAuth flow for Google Calendar."""
    if not os.path.exists(CREDENTIALS_FILE):
        raise FileNotFoundError(
            f"credentials.json not found at {CREDENTIALS_FILE}\n"
            "Please download OAuth 2.0 credentials from Google Cloud Console"
        )
    
    flow = Flow.from_client_secrets_file(
        CREDENTIALS_FILE,
        scopes=SCOPES,
        redirect_uri=redirect_uri
    )
    return flow


def sync_post_to_calendar(user_id: int, post: Dict[str, Any]) -> Optional[str]:
    """
    Sync a single post to Google Calendar.
    Returns event ID if successful.
    """
    creds = get_credentials(user_id)
    if not creds:
        return None
    
    auth = get_user_calendar_auth(user_id)
    if not auth or not auth['sync_enabled']:
        return None
    
    try:
        service = build('calendar', 'v3', credentials=creds)
        
        # Create event from post
        event = {
            'summary': f"📸 {post['title']}",
            'description': f"Type: {post['post_type'].upper()}\n\n{post['caption'] or ''}\n\nNotes: {post['notes'] or ''}",
            'start': {
                'dateTime': f"{post['post_date']}T12:00:00",
                'timeZone': 'America/New_York',  # TODO: Make configurable
            },
            'end': {
                'dateTime': f"{post['post_date']}T12:30:00",
                'timeZone': 'America/New_York',
            },
            'colorId': POST_TYPE_COLORS.get(post['post_type'], '1'),
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'popup', 'minutes': 30},
                ],
            },
        }
        
        calendar_id = auth['calendar_id'] or 'primary'
        created_event = service.events().insert(calendarId=calendar_id, body=event).execute()
        
        return created_event.get('id')
    
    except HttpError as e:
        print(f"Google Calendar API error: {e}")
        return None


def sync_all_posts(user_id: int, posts: list) -> Dict[str, int]:
    """
    Sync all posts to Google Calendar.
    Returns dict with success/failure counts.
    """
    results = {'success': 0, 'failed': 0}
    
    for post in posts:
        if post['status'] == 'scheduled':  # Only sync scheduled posts
            event_id = sync_post_to_calendar(user_id, post)
            if event_id:
                results['success'] += 1
            else:
                results['failed'] += 1
    
    # Update last sync time
    execute("""
        UPDATE google_calendar_auth
        SET last_sync_at = CURRENT_TIMESTAMP
        WHERE user_id = ?
    """, [user_id])
    
    return results


def is_calendar_connected(user_id: int) -> bool:
    """Check if user has connected Google Calendar."""
    auth = get_user_calendar_auth(user_id)
    return auth is not None and auth['access_token'] is not None


def is_sync_enabled(user_id: int) -> bool:
    """Check if calendar sync is enabled."""
    auth = get_user_calendar_auth(user_id)
    return auth is not None and auth['sync_enabled'] == 1
