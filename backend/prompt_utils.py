"""
prompt_utils.py
Validates and enhances user-provided text prompts before they are
sent to the Stable Diffusion API.
"""

import re

MIN_PROMPT_LENGTH = 3
MAX_PROMPT_LENGTH = 500

# Basic denylist for obviously disallowed content categories.
# This is a lightweight guard, not a substitute for the API's own
# safety filtering.
BLOCKED_TERMS = {
    "child sexual", "csam", "underage nude",
}

# Style suffixes a user can pick to quickly enrich a prompt
STYLE_PRESETS = {
    "none": "",
    "photorealistic": "photorealistic, 8k, highly detailed, professional photography",
    "digital-art": "digital art, trending on artstation, highly detailed, vibrant colors",
    "anime": "anime style, studio ghibli inspired, vibrant, detailed linework",
    "oil-painting": "oil painting, classical art style, rich textures, museum quality",
    "cyberpunk": "cyberpunk style, neon lights, futuristic, high contrast, cinematic",
    "watercolor": "watercolor painting, soft edges, pastel palette, artistic",
}

DEFAULT_NEGATIVE_PROMPT = (
    "blurry, low quality, distorted, disfigured, extra limbs, "
    "watermark, text, signature, bad anatomy"
)


class PromptValidationError(ValueError):
    pass


def validate_prompt(prompt: str) -> str:
    """Raises PromptValidationError if the prompt is invalid; otherwise
    returns a cleaned version of the prompt."""
    if prompt is None:
        raise PromptValidationError("Prompt is required.")

    cleaned = prompt.strip()
    cleaned = re.sub(r"\s+", " ", cleaned)

    if len(cleaned) < MIN_PROMPT_LENGTH:
        raise PromptValidationError(
            f"Prompt must be at least {MIN_PROMPT_LENGTH} characters."
        )
    if len(cleaned) > MAX_PROMPT_LENGTH:
        raise PromptValidationError(
            f"Prompt must be under {MAX_PROMPT_LENGTH} characters."
        )

    lowered = cleaned.lower()
    for term in BLOCKED_TERMS:
        if term in lowered:
            raise PromptValidationError("Prompt contains disallowed content.")

    return cleaned


def enhance_prompt(prompt: str, style: str = "none") -> str:
    """Appends a style preset suffix to the prompt, if one is selected."""
    suffix = STYLE_PRESETS.get(style, "")
    if suffix:
        return f"{prompt}, {suffix}"
    return prompt


def get_negative_prompt(custom_negative: str = "") -> str:
    """Combines the default negative prompt with any custom terms."""
    custom_negative = (custom_negative or "").strip()
    if custom_negative:
        return f"{DEFAULT_NEGATIVE_PROMPT}, {custom_negative}"
    return DEFAULT_NEGATIVE_PROMPT


def list_style_presets():
    return list(STYLE_PRESETS.keys())
