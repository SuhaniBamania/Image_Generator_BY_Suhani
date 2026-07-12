"""
app.py
Flask server exposing a small REST API around the Hugging Face
Stable Diffusion Inference API.

Run:
    export HF_API_TOKEN="hf_xxx...your_read_token"
    python app.py

Endpoints:
    GET  /api/health              -> liveness check
    GET  /api/styles              -> list of available style presets
    POST /api/generate            -> generate an image from a prompt
    GET  /api/gallery             -> list previously generated images (metadata)
    GET  /api/image/<image_id>    -> serve a stored image file
    DELETE /api/image/<image_id>  -> delete a stored image
"""

import time
import requests
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

import config
from prompt_utils import (
    validate_prompt,
    enhance_prompt,
    get_negative_prompt,
    list_style_presets,
    PromptValidationError,
)
from image_processor import postprocess_pipeline
import storage

app = Flask(__name__)
CORS(app)  # allow the React/Streamlit frontend to call this API in dev


def _clamp(value, bounds):
    lo, hi = bounds
    return max(lo, min(hi, value))


def call_huggingface_api(prompt: str, negative_prompt: str, params: dict) -> bytes:
    """Calls the HF Inference API and returns raw image bytes.
    Retries automatically on 503 (model cold-starting)."""
    if not config.HF_API_TOKEN:
        raise RuntimeError(
            "HF_API_TOKEN is not set. Export it as an environment variable "
            "before starting the server."
        )

    payload = {
        "inputs": prompt,
        "parameters": {
            "negative_prompt": negative_prompt,
            "num_inference_steps": params["num_inference_steps"],
            "guidance_scale": params["guidance_scale"],
            "width": params["width"],
            "height": params["height"],
        },
    }
    if params.get("seed") is not None:
        payload["parameters"]["seed"] = params["seed"]

    last_error = None
    for attempt in range(config.MAX_RETRIES):
        response = requests.post(
            config.HF_API_URL,
            headers=config.HEADERS,
            json=payload,
            timeout=config.REQUEST_TIMEOUT_SECONDS,
        )

        if response.status_code == 200:
            return response.content

        if response.status_code == 503:
            # Model is loading on HF's servers — wait and retry.
            last_error = "Model is loading on Hugging Face, retrying..."
            time.sleep(config.RETRY_BACKOFF_SECONDS)
            continue

        # Any other error — surface it immediately.
        try:
            detail = response.json()
        except ValueError:
            detail = response.text
        raise RuntimeError(f"Hugging Face API error ({response.status_code}): {detail}")

    raise RuntimeError(last_error or "Failed to generate image after retries.")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": config.HF_MODEL_ID})


@app.route("/api/styles", methods=["GET"])
def styles():
    return jsonify({"styles": list_style_presets()})


@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json(silent=True) or {}

    raw_prompt = data.get("prompt", "")
    style = data.get("style", "none")
    custom_negative = data.get("negative_prompt", "")

    try:
        clean_prompt = validate_prompt(raw_prompt)
    except PromptValidationError as e:
        return jsonify({"error": str(e)}), 400

    final_prompt = enhance_prompt(clean_prompt, style)
    negative_prompt = get_negative_prompt(custom_negative)

    # Merge user params with defaults, clamped to safe bounds
    params = dict(config.DEFAULT_PARAMS)
    for key in ("num_inference_steps", "guidance_scale", "width", "height"):
        if key in data:
            try:
                value = float(data[key]) if "." in str(data[key]) else int(data[key])
            except (TypeError, ValueError):
                continue
            params[key] = _clamp(value, config.PARAM_LIMITS[key])
    if "seed" in data and data["seed"] not in (None, ""):
        try:
            params["seed"] = int(data["seed"])
        except (TypeError, ValueError):
            pass

    post_opts = data.get("postprocess", {})

    try:
        raw_image_bytes = call_huggingface_api(final_prompt, negative_prompt, params)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 502

    try:
        final_bytes = postprocess_pipeline(
            raw_image_bytes,
            apply_sharpen=post_opts.get("sharpen", True),
            apply_contrast=post_opts.get("contrast", True),
            apply_color=post_opts.get("color", False),
            apply_denoise=post_opts.get("denoise", False),
            apply_upscale=post_opts.get("upscale", False),
            upscale_factor=post_opts.get("upscale_factor", 1.5),
            watermark=post_opts.get("watermark", False),
        )
    except Exception as e:
        # Fall back to the un-processed image rather than failing the request
        final_bytes = raw_image_bytes
        print(f"Post-processing failed, using raw image: {e}")

    entry = storage.save_image(
        final_bytes,
        prompt=final_prompt,
        params={
            **params,
            "style": style,
            "negative_prompt": negative_prompt,
        },
    )

    return jsonify({
        "id": entry["id"],
        "prompt": entry["prompt"],
        "params": entry["params"],
        "created_at": entry["created_at"],
        "image_url": f"/api/image/{entry['id']}",
    })


@app.route("/api/gallery", methods=["GET"])
def gallery():
    limit = request.args.get("limit", default=50, type=int)
    entries = storage.list_images(limit=limit)
    for e in entries:
        e["image_url"] = f"/api/image/{e['id']}"
    return jsonify({"images": entries})


@app.route("/api/image/<image_id>", methods=["GET"])
def get_image(image_id):
    path = storage.get_image_path(image_id)
    if not path:
        return jsonify({"error": "Image not found"}), 404
    return send_file(path, mimetype="image/png")


@app.route("/api/image/<image_id>", methods=["DELETE"])
def delete_image(image_id):
    deleted = storage.delete_image(image_id)
    if not deleted:
        return jsonify({"error": "Image not found"}), 404
    return jsonify({"status": "deleted", "id": image_id})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
