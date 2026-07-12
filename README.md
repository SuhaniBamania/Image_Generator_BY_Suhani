# AI Image Generator (Stable Diffusion API)

A minor project that generates images from text prompts using the
Hugging Face Inference API for Stable Diffusion, with a Flask backend
and a React frontend.

## 1. Objective & Use Cases
Generate images from natural-language text prompts for:
- Concept art / mood-boarding
- Quick illustration mockups
- Learning how diffusion-based text-to-image pipelines work end to end

## 2. Approach
Uses a pretrained diffusion model (default: `stabilityai/stable-diffusion-xl-base-1.0`)
served through Hugging Face's hosted **Inference API**, so no local GPU
is required — only a **read-only** Hugging Face API token.

## 3. Project Structure
```
ai-image-generator/
├── backend/
│   ├── app.py                 Flask server + API routes
│   ├── config.py              HF API config, constants
│   ├── image_processor.py     Post-processing pipeline (sharpen, contrast, upscale)
│   ├── prompt_utils.py        Prompt validation & style enhancement
│   ├── storage.py             Image & metadata storage (JSON + PNG files)
│   ├── test_prompts.py        Batch-tests sample prompts, writes a report
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── App.jsx
│       ├── components/
│       │   ├── ImageGenerator.jsx
│       │   ├── PromptInput.jsx
│       │   └── ImageGallery.jsx
│       ├── styles/App.css
│       └── api/client.js
├── data/
│   ├── prompts.json           Sample prompts for testing
│   └── generated_images/      Where generated PNGs are stored
└── README.md
```

## 4. Setup

### Get a Hugging Face read token
1. Create a free account at https://huggingface.co
2. Go to https://huggingface.co/settings/tokens
3. Create a token with **Read** access — this is enough to call the
   public Inference API.
4. Accept the model's usage terms on its model page if prompted
   (e.g. https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0).

### Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

export HF_API_TOKEN="hf_xxx_your_read_token"        # Windows: set HF_API_TOKEN=hf_xxx...
python app.py
```
Server runs at `http://localhost:5000`.

### Frontend
```bash
cd frontend
npm install
npm start
```
App runs at `http://localhost:3000` and calls the Flask API at
`http://localhost:5000/api` by default (override with the
`REACT_APP_API_BASE` env var).

> Prefer a zero-setup UI instead of React? You can swap the frontend
> for a single-file Streamlit or Gradio app that calls the same
> `/api/generate` endpoint — see "Alternative UI" below.

## 5. API Reference
| Method | Route                | Description                          |
|--------|-----------------------|--------------------------------------|
| GET    | `/api/health`          | Liveness check                       |
| GET    | `/api/styles`          | List available style presets         |
| POST   | `/api/generate`        | Generate an image from a prompt      |
| GET    | `/api/gallery`         | List previously generated images     |
| GET    | `/api/image/<id>`      | Fetch a stored image file            |
| DELETE | `/api/image/<id>`      | Delete a stored image                |

`POST /api/generate` body:
```json
{
  "prompt": "a fox wearing a tiny wizard hat",
  "style": "digital-art",
  "negative_prompt": "",
  "num_inference_steps": 30,
  "guidance_scale": 7.5,
  "seed": null,
  "postprocess": { "sharpen": true, "contrast": true, "upscale": false }
}
```

## 6. Parameters Explained
- **num_inference_steps** (10-75): more steps → more refined image, slower generation.
- **guidance_scale** (1-20): how strictly the model follows the prompt; too high can over-saturate/distort.
- **seed**: fixing a seed makes generation reproducible; leave blank for a random image each time.

## 7. Testing With Different Prompt Styles
`data/prompts.json` contains sample prompts drawn from the style of
public prompt datasets:
- Kaggle: https://www.kaggle.com/datasets/harshitshankhdhar/stable-diffusion-prompts
- Hugging Face: https://huggingface.co/datasets/diffusers/prompts

Run the batch test (with the Flask server already running):
```bash
cd backend
python test_prompts.py
```
This generates one image per sample prompt/style and writes
`data/test_report.md` summarizing status, timing, and parameters used
— useful for comparing how styles (`photorealistic`, `anime`,
`cyberpunk`, etc.) affect output.

## 8. Alternative UI (Streamlit/Gradio)
If you'd rather not run React, a minimal Streamlit app can hit the
same backend:
```python
import streamlit as st
import requests

st.title("AI Image Generator")
prompt = st.text_input("Prompt")
style = st.selectbox("Style", ["none", "photorealistic", "anime", "cyberpunk"])
if st.button("Generate") and prompt:
    resp = requests.post("http://localhost:5000/api/generate",
                          json={"prompt": prompt, "style": style})
    if resp.ok:
        data = resp.json()
        st.image(f"http://localhost:5000{data['image_url']}")
    else:
        st.error(resp.json().get("error"))
```
Save as `app_streamlit.py` and run `streamlit run app_streamlit.py`.

## 9. Notes on the Read-Only HF Token
A **read** token is sufficient here because the Inference API only
requires read/inference permission on public models — it does not
need write access to your HF account. Never commit the token; always
pass it via the `HF_API_TOKEN` environment variable.

## 10. References
- Stable Diffusion: https://github.com/CompVis/stable-diffusion
- Diffusers: https://github.com/huggingface/diffusers
- AUTOMATIC1111 WebUI (inspiration for advanced params): https://github.com/AUTOMATIC1111/stable-diffusion-webui
