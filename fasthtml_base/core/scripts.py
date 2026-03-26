"""Scripts/AI module using task-aware OpenAI-compatible providers."""
import os
import re
from typing import List, Dict, Any, Optional
from openai import OpenAI

FALLBACK_BASE_URL = "http://localhost:11434/v1"
FALLBACK_API_KEY = "ollama"
FALLBACK_MODEL = "nfw-monica-8b-64k"
FALLBACK_MODELS = [
    "nfw-monica-8b-64k",
    "llama3.2",
    "mistral",
    "codellama",
]


def normalize_task_name(task: Optional[str]) -> str:
    if not task:
        return "default"
    normalized = re.sub(r"[^a-z0-9]+", "_", task.strip().lower()).strip("_")
    return normalized or "default"


def get_task_env_prefix(task: Optional[str]) -> str:
    return f"AI_TASK_{normalize_task_name(task).upper()}_"


def get_ai_provider_settings(task: Optional[str] = None) -> Dict[str, str]:
    prefix = get_task_env_prefix(task)
    return {
        "provider_name": os.getenv(f"{prefix}PROVIDER_NAME") or os.getenv("AI_PROVIDER_NAME", "OpenAI-compatible provider"),
        "base_url": os.getenv(f"{prefix}BASE_URL") or os.getenv("AI_PROVIDER_BASE_URL") or os.getenv("OPENAI_BASE_URL") or os.getenv("OLLAMA_BASE_URL") or FALLBACK_BASE_URL,
        "api_key": os.getenv(f"{prefix}API_KEY") or os.getenv("AI_PROVIDER_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("OLLAMA_API_KEY") or FALLBACK_API_KEY,
        "default_model": os.getenv(f"{prefix}DEFAULT_MODEL") or os.getenv(f"{prefix}MODEL") or os.getenv("AI_DEFAULT_MODEL") or os.getenv("OPENAI_MODEL") or os.getenv("OLLAMA_DEFAULT_MODEL") or FALLBACK_MODEL,
    }


def get_default_model(task: Optional[str] = None) -> str:
    return get_ai_provider_settings(task)["default_model"]


DEFAULT_MODEL = get_default_model()


def get_available_models(task: Optional[str] = None) -> List[str]:
    prefix = get_task_env_prefix(task)
    configured_models = os.getenv(f"{prefix}AVAILABLE_MODELS") or os.getenv("AI_AVAILABLE_MODELS")
    if configured_models:
        return [model.strip() for model in configured_models.split(",") if model.strip()]
    return FALLBACK_MODELS.copy()


def get_ai_client(task: Optional[str] = None) -> OpenAI:
    settings = get_ai_provider_settings(task)
    client_kwargs = {"api_key": settings["api_key"]}
    if settings["base_url"]:
        client_kwargs["base_url"] = settings["base_url"]
    return OpenAI(**client_kwargs)


def create_chat_completion(task: Optional[str] = None, **kwargs):
    return get_ai_client(task).chat.completions.create(**kwargs)

# Common fallback models that work well for local or hosted setups:
# - dolphin-mixtral:latest (highly recommended for adult content)
# - nous-hermes2-mixtral (good for creative content)
# - mistral-openorca (balanced, less censored)
# - neural-chat (general purpose)
# 
# For local testing, you can still point the provider config at a local OpenAI-compatible endpoint.


def generate_captions(
    content_type: str,
    tone: str = "friendly",
    length: str = "short",
    context: str = "",
    count: int = 3,
    model: str = None
) -> List[str]:
    """
    Generate captions using the configured AI provider.
    
    Args:
        content_type: Type of content (e.g., "gym selfie", "morning light", "PPV teaser")
        tone: Tone of caption ("friendly", "flirty", "professional", "casual")
        length: Length of caption ("short", "medium", "long")
        context: Additional context or details
        count: Number of captions to generate
        model: Model to use for the captions task
    
    Returns:
        List of generated captions
    """
    if model is None:
        model = get_default_model("captions")
    
    # Build prompt based on parameters
    length_guide = {
        "short": "1-2 sentences, under 100 characters",
        "medium": "2-4 sentences, 100-200 characters",
        "long": "4+ sentences, over 200 characters"
    }
    
    prompt = f"""You are a professional social media caption writer for content creators.

Generate {count} engaging captions for the following content:

Content Type: {content_type}
Tone: {tone}
Length: {length} ({length_guide.get(length, 'short')})
{f'Additional Context: {context}' if context else ''}

Requirements:
- Be authentic and engaging
- Use appropriate emojis sparingly
- Match the {tone} tone perfectly
- Keep it {length_guide.get(length, 'short')}
- Make it clickable and interesting
- Each caption should be unique and different

Return ONLY the captions, one per line, numbered 1-{count}."""

    try:
        response = create_chat_completion(
            task="captions",
            model=model,
            messages=[
                {"role": "system", "content": "You are a creative caption writer. Return only the captions, nothing else."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=500
        )
        
        # Parse response
        content = response.choices[0].message.content.strip()
        
        # Split by lines and clean up
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        
        # Remove numbering if present
        captions = []
        for line in lines:
            # Remove "1.", "2.", etc at start
            clean = line.lstrip('0123456789.)- ')
            if clean:
                captions.append(clean)
        
        return captions[:count] if captions else ["Caption generation failed"]
    
    except Exception as e:
        print(f"AI provider error: {e}")
        return [f"Error: {str(e)}"]


def generate_content_ideas(
    niche: str = "content creator",
    recent_performance: str = "",
    count: int = 5,
    model: str = None
) -> List[Dict[str, str]]:
    """
    Generate content ideas based on niche and performance.
    
    Returns list of dicts with 'title' and 'description'
    """
    if model is None:
        model = get_default_model("content_ideas")
    
    prompt = f"""You are a content strategist helping creators plan engaging content.

Niche: {niche}
{f'What works well: {recent_performance}' if recent_performance else ''}

Generate {count} unique content ideas that would perform well. For each idea provide:
- A catchy title (5-8 words)
- A brief description (1-2 sentences)

Format EXACTLY as:
TITLE: [title text]
DESC: [description text]

Generate {count} ideas now."""

    try:
        response = create_chat_completion(
            task="content_ideas",
            model=model,
            messages=[
                {"role": "system", "content": "You are a content strategist. Follow the format exactly."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.9,
            max_tokens=800
        )
        
        content = response.choices[0].message.content.strip()
        
        # Parse title/desc pairs
        ideas = []
        lines = content.split('\n')
        current_title = ""
        
        for line in lines:
            line = line.strip()
            if line.startswith('TITLE:'):
                current_title = line.replace('TITLE:', '').strip()
            elif line.startswith('DESC:') and current_title:
                desc = line.replace('DESC:', '').strip()
                ideas.append({
                    'title': current_title,
                    'description': desc
                })
                current_title = ""
        
        return ideas[:count] if ideas else [{'title': 'Error', 'description': 'Generation failed'}]
    
    except Exception as e:
        print(f"AI provider error: {e}")
        return [{'title': 'Error', 'description': str(e)}]


def generate_dm_response(fan_message: str, fan_tier: str = "subscriber", tone: str = "flirty", model: str = None) -> list:
    """Generate flirty DM responses to a fan's message."""
    if model is None:
        model = get_default_model("dm_response")
        
    prompt = f"""You're a confident, flirty OnlyFans creator responding to a {fan_tier}'s message.

Fan's message: "{fan_message}"
Tone: {tone}

Generate 3 different responses (sweet, playful, spicy). Keep them natural and engaging.
Return ONLY the 3 responses, numbered 1-3."""
    
    try:
        response = create_chat_completion(
            task="dm_response",
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.9
        )
        
        content = response.choices[0].message.content.strip()
        responses = []
        for line in content.split('\n'):
            line = line.strip()
            if line and len(line) > 10:
                cleaned = line.lstrip('0123456789.)-] ')
                if cleaned:
                    responses.append(cleaned)
        
        return responses[:3] if responses else ["Thanks babe! 💕"]
    except Exception as e:
        return [f"Error: {e}"]


def generate_ppv_description(content_type: str, theme: str = "", vibe: str = "teasing", model: str = None) -> str:
    """Generate enticing PPV description."""
    if model is None:
        model = get_default_model("ppv_description")
        
    prompt = f"""Write a PPV description for OnlyFans.

Content: {content_type}
Theme: {theme if theme else "surprise"}
Vibe: {vibe}

2-3 sentences that create curiosity. Include emojis. Be flirty.
Return ONLY the description."""
    
    try:
        response = create_chat_completion(
            task="ppv_description",
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0.8
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error: {e}"


def generate_profile_bio(niche: str, personality: str = "", selling_point: str = "", model: str = None) -> str:
    """Generate profile bio."""
    if model is None:
        model = get_default_model("profile_bio")
        
    prompt = f"""Write an OnlyFans bio.

Niche: {niche}
Personality: {personality if personality else "confident, fun"}
Unique: {selling_point if selling_point else "genuine"}

3-4 sentences. Attention-grabbing. Use emojis.
Return ONLY the bio."""
    
    try:
        response = create_chat_completion(
            task="profile_bio",
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.8
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error: {e}"


def generate_reengagement(days_inactive: int = 30, fan_tier: str = "subscriber", model: str = None) -> list:
    """Generate re-engagement messages."""
    if model is None:
        model = get_default_model("reengagement")
        
    prompt = f"""Generate 3 re-engagement messages for a {fan_tier} inactive {days_inactive} days.

Be friendly, create FOMO, give reason to return.
1-2 sentences each. Use emojis.
Return ONLY the 3 messages, numbered 1-3."""
    
    try:
        response = create_chat_completion(
            task="reengagement",
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.9
        )
        
        content = response.choices[0].message.content.strip()
        messages = []
        for line in content.split('\n'):
            line = line.strip()
            if line and len(line) > 10:
                cleaned = line.lstrip('0123456789.)-] ')
                if cleaned:
                    messages.append(cleaned)
        
        return messages[:3] if messages else ["Hey stranger! Miss you 💕"]
    except Exception as e:
        return [f"Error: {e}"]


def generate_story(people: str, plot: str, length: int = 3, spice_level: int = 5, model: str = None) -> str:
    """Generate a 'true story from last weekend'."""
    if model is None:
        model = get_default_model("story")
    
    # Adjust spice descriptor
    spice_descriptors = {
        0: "completely innocent and sweet",
        1: "very mild flirtation",
        2: "light flirtation and innuendo",
        3: "moderate flirtation with some suggestive content",
        4: "noticeably flirty with clear suggestive themes",
        5: "moderately spicy with explicit romantic tension",
        6: "quite spicy with adult themes",
        7: "very spicy and explicit",
        8: "extremely spicy and detailed",
        9: "intensely explicit adult content",
        10: "maximum spice, nothing held back"
    }
    
    spice_desc = spice_descriptors.get(spice_level, "moderate")
        
    prompt = f"""Write a first-person "true story from last weekend" for an OnlyFans creator to share with fans.

People involved: {people}
Plot scenario: {plot}
Length: {length} paragraphs
Spice level: {spice_level}/10 ({spice_desc})

Write an engaging, believable story that sounds authentic. Make it exciting and fun. 
Write in first person ("I"). Make it {length} paragraphs long.
Keep the spice level at {spice_level}/10 - {spice_desc}.

Write ONLY the story, no titles or extra commentary."""
    
    try:
        response = create_chat_completion(
            task="story",
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.9
        )
        
        story = response.choices[0].message.content.strip()
        
        # Convert to HTML paragraphs
        paragraphs = story.split('\n\n')
        html_story = ''.join([f'<p class="mb-4">{p.strip()}</p>' for p in paragraphs if p.strip()])
        
        return html_story
    except Exception as e:
        return f"<p>Error generating story: {e}</p>"


def generate_show_plan(content_type: str, duration: int, activity_count: int, resources: str, 
                       vibe: str, special: str = "", model: str = None) -> str:
    """Generate a choreographed show/PPV flow with timing and transitions."""
    if model is None:
        model = get_default_model("show_plan")

    resource_list = [r.strip() for r in resources.split(',') if r.strip()] if resources else []

    if activity_count and activity_count > 0:
        structure = f"{activity_count} distinct activities"
    else:
        structure = f"{duration} minutes total duration"

    prompt = f"""You're a creative director helping an OnlyFans creator plan their {content_type}.

STRUCTURE: {structure}
VIBE: {vibe}
AVAILABLE RESOURCES: {', '.join(resource_list) if resource_list else 'Creator will improvise'}
{f'SPECIAL REQUESTS: {special}' if special else ''}

Create a detailed flow/script with:
- Clear timing for each segment
- Smooth transitions between activities
- Specific use of available resources
- Camera angle/positioning suggestions
- Energy/pacing notes
- Natural progression that builds anticipation

Format as a timeline with timing markers. Be specific and actionable.
Make it exciting and well-paced!

Write the complete show flow."""

    try:
        response = create_chat_completion(
            task="show_plan",
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1200,
            temperature=0.8
        )

        plan = response.choices[0].message.content.strip()

        lines = plan.split('\n')
        html_plan = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if any(marker in line.lower() for marker in ['minute', 'min', '0:00', 'start', 'opening', 'finale', 'closing']):
                html_plan.append(f'<h3 class="font-bold text-lg mt-4 mb-2 text-primary">{line}</h3>')
            elif line.startswith(('-', '*', '•')):
                html_plan.append(f'<li class="ml-4">{line[1:].strip()}</li>')
            else:
                html_plan.append(f'<p class="mb-2">{line}</p>')

        return ''.join(html_plan)
    except Exception as e:
        return f"<p>Error generating show plan: {e}</p>"


def test_ai_provider_connection() -> Dict[str, Any]:
    """Test if the configured AI provider is reachable."""
    settings = get_ai_provider_settings("scripts_status")
    try:
        response = create_chat_completion(
            task="scripts_status",
            model=settings["default_model"],
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        return {
            "status": "connected",
            "model": settings["default_model"],
            "message": f"{settings['provider_name']} is reachable. Using model: {settings['default_model']}",
            "base_url": settings["base_url"]
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "base_url": settings["base_url"]
        }
