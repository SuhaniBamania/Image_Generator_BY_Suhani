"""
config.py
Central configuration for the AI Image Generator backend.

IMPORTANT (read-only HF token):
A Hugging Face "read" token is enough to CALL the Inference API for
public models. Never commit your real token to source control — use
an environment variable instead.

Get a token at: https://huggingface.co/settings/tokens
"""

import os

# --- Hugging Face API config -------------------------------------------------
HF_API_TOKEN = os.environ.get("HF_API_TOKEN", "")  # set via env var, never hardcode
HF_MODEL_ID = os.environ.get("HF_MODEL_ID", "black-forest-labs/FLUX.1-schnell")
HF_API_URL = f"https://router.huggingface.co/hf-inference/models/{HF_MODEL_ID}"

HEADERS = {
    "Authorization": f"Bearer {HF_API_TOKEN}",
    "Content-Type": "application/json",
}

# --- Default generation parameters -------------------------------------------
DEFAULT_PARAMS = {
    "num_inference_steps": 30,   # more steps = higher quality, slower
    "guidance_scale": 7.5,       # how closely the image follows the prompt
    "width": 512,
    "height": 512,
    "seed": None,                # None = random seed each time
}

# Reasonable bounds so the UI/API can't request something absurd
PARAM_LIMITS = {
    "num_inference_steps": (10, 75),
    "guidance_scale": (1.0, 20.0),
    "width": (256, 1024),
    "height": (256, 1024),
}

# --- Storage config -----------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE_STORAGE_DIR = os.path.join(BASE_DIR, "data", "generated_images")
METADATA_FILE = os.path.join(BASE_DIR, "data", "metadata.json")

# --- Request behavior ----------------------------------------------------------
REQUEST_TIMEOUT_SECONDS = 60
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 5  # HF free inference can "cold start" a model (503)
