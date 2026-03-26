"""AI Chat Assistant with usage tracking and limits."""
from datetime import datetime
from typing import Dict, Any, List, Optional
from openai import OpenAI
from core.db import query_all, query_one, execute
from core.scripts import DEFAULT_MODEL

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# Usage limits per plan (messages per month)
USAGE_LIMITS = {
    'starter': 50,
    'pro': 200,
    'enterprise': 999999  # Unlimited
}

# Available models
AVAILABLE_MODELS = [
    'nfw-monica-8b-64k',
    'llama3.2',
    'mistral',
    'codellama',
]


def get_usage_this_month(user_id: int) -> Dict[str, int]:
    """Get user's chat usage for current month."""
    year_month = datetime.now().strftime('%Y-%m')
    usage = query_one("SELECT message_count FROM chat_usage WHERE user_id = ? AND year_month = ?", 
                     [user_id, year_month])
    
    # Get user's plan
    user_plan = query_one("SELECT subscription_plan FROM user WHERE id = ?", [user_id])
    plan = user_plan['subscription_plan'] if (user_plan and user_plan['subscription_plan']) else 'starter'
    limit = USAGE_LIMITS.get(plan, 50)
    
    count = usage['message_count'] if usage else 0
    
    return {
        'used': count,
        'limit': limit,
        'remaining': max(0, limit - count),
        'plan': plan
    }


def increment_usage(user_id: int) -> bool:
    """Increment usage counter. Returns False if limit exceeded."""
    usage = get_usage_this_month(user_id)
    
    if usage['remaining'] <= 0:
        return False  # Limit exceeded
    
    year_month = datetime.now().strftime('%Y-%m')
    execute("""
        INSERT INTO chat_usage (user_id, year_month, message_count)
        VALUES (?, ?, 1)
        ON CONFLICT(user_id, year_month) 
        DO UPDATE SET message_count = message_count + 1
    """, [user_id, year_month])
    
    return True


def create_thread(user_id: int, title: str, model: str = None, system_prompt: str = None) -> int:
    """Create new chat thread."""
    if not model:
        model = DEFAULT_MODEL
    
    thread_id = execute("""
        INSERT INTO chat_thread (user_id, title, model_name, system_prompt)
        VALUES (?, ?, ?, ?)
    """, [user_id, title, model, system_prompt])
    
    return thread_id


def get_user_threads(user_id: int, limit: int = 20) -> List[Dict[str, Any]]:
    """Get user's recent chat threads."""
    return query_all("""
        SELECT * FROM chat_thread 
        WHERE user_id = ? 
        ORDER BY updated_at DESC 
        LIMIT ?
    """, [user_id, limit])


def get_thread_messages(thread_id: int) -> List[Dict[str, Any]]:
    """Get all messages in a thread."""
    return query_all("""
        SELECT * FROM chat_message 
        WHERE thread_id = ? 
        ORDER BY created_at
    """, [thread_id])


def add_message(thread_id: int, role: str, content: str) -> int:
    """Add message to thread."""
    msg_id = execute("""
        INSERT INTO chat_message (thread_id, role, content)
        VALUES (?, ?, ?)
    """, [thread_id, role, content])
    
    # Update thread
    execute("""
        UPDATE chat_thread 
        SET message_count = message_count + 1,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, [thread_id])
    
    return msg_id


def send_chat_message(thread_id: int, user_message: str, user_id: int) -> Optional[str]:
    """Send message and get AI response."""
    # Check usage limit
    if not increment_usage(user_id):
        return None  # Limit exceeded
    
    # Get thread info
    thread = query_one("SELECT model_name, system_prompt FROM chat_thread WHERE id = ?", [thread_id])
    if not thread:
        return None
    
    # Add user message
    add_message(thread_id, 'user', user_message)
    
    # Get conversation history
    messages = get_thread_messages(thread_id)
    
    # Build messages for API
    api_messages = []
    if thread['system_prompt']:
        api_messages.append({"role": "system", "content": thread['system_prompt']})
    
    for msg in messages:
        if msg['role'] in ['user', 'assistant']:
            api_messages.append({"role": msg['role'], "content": msg['content']})
    
    # Get AI response
    try:
        response = client.chat.completions.create(
            model=thread['model_name'],
            messages=api_messages,
            temperature=0.7,
            max_tokens=800
        )
        
        ai_response = response.choices[0].message.content.strip()
        add_message(thread_id, 'assistant', ai_response)
        
        return ai_response
    
    except Exception as e:
        return f"Error: {str(e)}"


def delete_thread(thread_id: int) -> None:
    """Delete a chat thread."""
    execute("DELETE FROM chat_thread WHERE id = ?", [thread_id])


def save_prompt(user_id: int, name: str, prompt_text: str, category: str = "") -> int:
    """Save a prompt to library."""
    return execute("""
        INSERT INTO saved_prompt (user_id, name, prompt_text, category)
        VALUES (?, ?, ?, ?)
    """, [user_id, name, prompt_text, category])


def get_saved_prompts(user_id: int) -> List[Dict[str, Any]]:
    """Get user's saved prompts."""
    return query_all("""
        SELECT * FROM saved_prompt 
        WHERE user_id = ? 
        ORDER BY category, name
    """, [user_id])


def use_saved_prompt(prompt_id: int) -> Optional[str]:
    """Get prompt and increment use count."""
    execute("UPDATE saved_prompt SET use_count = use_count + 1 WHERE id = ?", [prompt_id])
    prompt = query_one("SELECT prompt_text FROM saved_prompt WHERE id = ?", [prompt_id])
    return prompt['prompt_text'] if prompt else None


def delete_prompt(prompt_id: int) -> None:
    """Delete a saved prompt."""
    execute("DELETE FROM saved_prompt WHERE id = ?", [prompt_id])
