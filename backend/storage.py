"""
storage.py
Handles saving generated images to disk along with JSON metadata
(prompt, parameters, timestamp, seed) and retrieving the gallery.
"""

import os
import json
import uuid
from datetime import datetime, timezone

from config import IMAGE_STORAGE_DIR, METADATA_FILE

os.makedirs(IMAGE_STORAGE_DIR, exist_ok=True)


def _load_metadata() -> list:
    if not os.path.exists(METADATA_FILE):
        return []
    try:
        with open(METADATA_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def _save_metadata(entries: list) -> None:
    os.makedirs(os.path.dirname(METADATA_FILE), exist_ok=True)
    with open(METADATA_FILE, "w") as f:
        json.dump(entries, f, indent=2)


def save_image(image_bytes: bytes, prompt: str, params: dict) -> dict:
    """Saves an image file + its metadata entry. Returns the metadata dict."""
    image_id = str(uuid.uuid4())
    filename = f"{image_id}.png"
    filepath = os.path.join(IMAGE_STORAGE_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(image_bytes)

    entry = {
        "id": image_id,
        "filename": filename,
        "prompt": prompt,
        "params": params,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    entries = _load_metadata()
    entries.append(entry)
    _save_metadata(entries)

    return entry


def list_images(limit: int = 50) -> list:
    """Returns most-recent-first metadata entries."""
    entries = _load_metadata()
    return list(reversed(entries))[:limit]


def get_image_path(image_id: str):
    entries = _load_metadata()
    for entry in entries:
        if entry["id"] == image_id:
            return os.path.join(IMAGE_STORAGE_DIR, entry["filename"])
    return None


def delete_image(image_id: str) -> bool:
    entries = _load_metadata()
    remaining = [e for e in entries if e["id"] != image_id]
    if len(remaining) == len(entries):
        return False  # nothing removed

    deleted_entry = next(e for e in entries if e["id"] == image_id)
    filepath = os.path.join(IMAGE_STORAGE_DIR, deleted_entry["filename"])
    if os.path.exists(filepath):
        os.remove(filepath)

    _save_metadata(remaining)
    return True
