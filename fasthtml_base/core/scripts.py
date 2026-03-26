"""Scripts/AI module for caption generation using Ollama."""
import os
from typing import List, Dict, Any, Optional
from openai import OpenAI

# Ollama client in OpenAI-compatible mode
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY", "ollama")

# Default model - change this to your preferred uncensored model!
# Good options: "nfw-monica-8b-64k", "dolphin-mixtral", "nous-hermes2", "mistral-openorca"
DEFAULT_MODEL = os.getenv("OLLAMA_DEFAULT_MODEL", "nfw-monica-8b-64k")

client = OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key=OLLAMA_API_KEY
)

# Common uncensored models that work well for adult content:
# - dolphin-mixtral:latest (highly recommended for adult content)
# - nous-hermes2-mixtral (good for creative content)
# - mistral-openorca (balanced, less censored)
# - neural-chat (general purpose)
# 
# To use: ollama pull dolphin-mixtral
# Then set DEFAULT_MODEL = "dolphin-mixtral" above


def generate_captions(
    content_type: str,
    tone: str = "friendly",
    length: str = "short",
    context: str = "",
    count: int = 3,
    model: str = None
) -> List[str]:
    """
    Generate captions using Ollama.
    
    Args:
        content_type: Type of content (e.g., "gym selfie", "morning light", "PPV teaser")
        tone: Tone of caption ("friendly", "flirty", "professional", "casual")
        length: Length of caption ("short", "medium", "long")
        context: Additional context or details
        count: Number of captions to generate
        model: Ollama model to use (defaults to DEFAULT_MODEL)
    
    Returns:
        List of generated captions
    """
    if model is None:
        model = DEFAULT_MODEL
    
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
        response = client.chat.completions.create(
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
        print(f"Ollama error: {e}")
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
        model = DEFAULT_MODEL
    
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
        response = client.chat.completions.create(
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
        print(f"Ollama error: {e}")
        return [{'title': 'Error', 'description': str(e)}]


def generate_dm_response(fan_message: str, fan_tier: str = "subscriber", tone: str = "flirty", model: str = None) -> list:
    """Generate flirty DM responses to a fan's message."""
    if model is None:
        model = DEFAULT_MODEL
        
    prompt = f"""You're a confident, flirty OnlyFans creator responding to a {fan_tier}'s message.

Fan's message: "{fan_message}"
Tone: {tone}

Generate 3 different responses (sweet, playful, spicy). Keep them natural and engaging.
Return ONLY the 3 responses, numbered 1-3."""
    
    try:
        response = client.chat.completions.create(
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
        model = DEFAULT_MODEL
        
    prompt = f"""Write a PPV description for OnlyFans.

Content: {content_type}
Theme: {theme if theme else "surprise"}
Vibe: {vibe}

2-3 sentences that create curiosity. Include emojis. Be flirty.
Return ONLY the description."""
    
    try:
        response = client.chat.completions.create(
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
        model = DEFAULT_MODEL
        
    prompt = f"""Write an OnlyFans bio.

Niche: {niche}
Personality: {personality if personality else "confident, fun"}
Unique: {selling_point if selling_point else "genuine"}

3-4 sentences. Attention-grabbing. Use emojis.
Return ONLY the bio."""
    
    try:
        response = client.chat.completions.create(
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
        model = DEFAULT_MODEL
        
    prompt = f"""Generate 3 re-engagement messages for a {fan_tier} inactive {days_inactive} days.

Be friendly, create FOMO, give reason to return.
1-2 sentences each. Use emojis.
Return ONLY the 3 messages, numbered 1-3."""
    
    try:
        response = client.chat.completions.create(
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
        model = DEFAULT_MODEL
    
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
        response = client.chat.completions.create(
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
        model = DEFAULT_MODEL
    
    # Parse resources
    resource_list = [r.strip() for r in resources.split(',') if r.strip()] if resources else []
    
    # Determine structure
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
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1200,
            temperature=0.8
        )
        
        plan = response.choices[0].message.content.strip()
        
        # Convert to HTML with nice formatting
        lines = plan.split('\n')
        html_plan = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Headers (timing markers)
            if any(marker in line.lower() for marker in ['minute', 'min', '0:00', 'start', 'opening', 'finale', 'closing']):
                html_plan.append(f'<h3 class="font-bold text-lg mt-4 mb-2 text-primary">{line}</h3>')
            # Bullet points
            elif line.startswith(('-', '*', '•')):
                html_plan.append(f'<li class="ml-4">{line[1:].strip()}</li>')
            # Regular content
            else:
                html_plan.append(f'<p class="mb-2">{line}</p>')
        
        return ''.join(html_plan)
    except Exception as e:
        return f"<p>Error generating show plan: {e}</p>"


def test_ollama_connection() -> Dict[str, Any]:
    """Test if Ollama is running and accessible."""
    try:
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        return {
            "status": "connected",
            "model": DEFAULT_MODEL,
            "message": f"Ollama is running! Using model: {DEFAULT_MODEL}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
